"""Run with Blender: blender -b --python examples/build_pavilion.py.

Creates an original procedural pavilion, native source, FBX, preview, and audit.
This is procedural geometry; the ML component predicts duration only.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "pavilion"
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"


def material(name, color, roughness=0.5, metallic=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = roughness
    shader.inputs["Metallic"].default_value = metallic
    return m


stone = material("Warm limestone", (0.64, 0.58, 0.47))
dark = material("Bronze frames", (0.055, 0.07, 0.065), 0.3, 0.65)
wood = material("Honey oak", (0.38, 0.19, 0.065))
green = material("Planting", (0.13, 0.23, 0.08))
ground = material("Site", (0.28, 0.30, 0.25))
glass = material("Blue glazing", (0.16, 0.29, 0.33), 0.15, 0.15)
glass.node_tree.nodes.get("Principled BSDF").inputs["Transmission Weight"].default_value = 0.75


def box(name, location, size, mat, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    o = bpy.context.object
    o.name = name
    o.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new("Edge highlights", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return o


box("Site plinth", (0, 0, -0.22), (22, 18, 0.3), ground)
box("Pavilion terrace 12m x 8m", (0, 0, 0), (12, 8, 0.25), stone)
for i in range(3):
    box("Entry step %02d" % i, (0, -4.25-i*0.35, -0.04-i*0.07), (5, 0.36, 0.14), stone)
for x in (-5.3, 0, 5.3):
    for y in (-3.3, 3.3):
        box("Bronze structural column", (x, y, 1.8), (0.16, 0.16, 3.35), dark)
box("Floating canopy", (0, 0, 3.58), (12.4, 8.4, 0.25), stone)
box("Oak soffit", (0, 0, 3.42), (11.8, 7.8, 0.07), wood)
for i in range(27):
    box("East screen louver %02d" % i, (5.45, -3.1+i*0.24, 1.8), (0.12, 0.08, 3.1), wood, 0.01)
for i in range(5):
    x = -4.3 + i*2.15
    box("Rear glazing bay %02d" % i, (x, 3.25, 1.78), (2.05, 0.035, 3.2), glass, 0)
    box("Rear mullion %02d" % i, (x-1.055, 3.25, 1.78), (0.055, 0.08, 3.25), dark, 0.006)
for x in (-3.6, 2.8):
    box("Oak bench seat", (x, 1.4, 0.65), (2.6, 0.7, 0.14), wood)
    for dx in (-0.95, 0.95):
        box("Bench support", (x+dx, 1.4, 0.36), (0.13, 0.55, 0.48), dark)
for x in (-7.2, 7.2):
    box("Raised planter", (x, 0.3, 0.15), (1.5, 5.5, 0.5), stone)
    for y in (-1.5, -0.3, 0.9, 2.1):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.7, location=(x, y, 0.65))
        o = bpy.context.object
        o.name = "Clipped planting"
        o.scale.z = 0.65
        o.data.materials.append(green)

bpy.ops.object.camera_add(location=(16, -20, 12))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, 1.2)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 24
scene.camera = camera
bpy.ops.object.light_add(type="SUN", location=(0, 0, 8))
bpy.context.object.rotation_euler = (math.radians(25), math.radians(-25), math.radians(-30))
bpy.context.object.data.energy = 3
scene.world = bpy.data.worlds.new("Daylight")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.72, 0.9, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.45
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.cycles.use_denoising = True
scene.render.resolution_x = 1400
scene.render.resolution_y = 1000
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = str(OUT / "pavilion-preview.png")

bpy.ops.object.select_all(action="DESELECT")
meshes = [o for o in scene.objects if o.type == "MESH"]
for o in meshes:
    o.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(OUT / "pavilion.fbx"), use_selection=True,
                         object_types={"MESH"}, apply_unit_scale=True, bake_anim=False)
triangles = sum(len(p.vertices)-2 for o in meshes for p in o.data.polygons)
report = {"units": "meters", "terrace_dimensions": [12, 8], "mesh_objects": len(meshes),
          "source_triangles": triangles, "native_save": "PASS", "fbx_export": "PASS",
          "d5_import": "NOT_CHECKED", "d5_render": "NOT_CHECKED"}
(OUT / "scene.json").write_text(json.dumps({"triangles_millions": triangles/1e6,
    "textures_gb": 0, "lights": 1, "output_megapixels": 1.4}, indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "pavilion.blend"))
bpy.ops.render.render(write_still=True)
bpy.ops.wm.open_mainfile(filepath=str(OUT / "pavilion.blend"))
report["native_reopen"] = "PASS" if len([o for o in bpy.context.scene.objects if o.type == "MESH"]) == len(meshes) else "FAIL"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(OUT / "pavilion.fbx"))
imported = [o for o in bpy.context.scene.objects if o.type == "MESH"]
report["fbx_reimport_objects"] = len(imported)
report["fbx_roundtrip"] = "PASS" if len(imported) == len(meshes) else "FAIL"
report["finite_vertices"] = "PASS" if all(math.isfinite(v) for o in imported for p in o.data.vertices for v in p.co) else "FAIL"
(OUT / "validation.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report))
