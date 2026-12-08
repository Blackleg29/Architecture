# Verification on 8 December 2026

## Local Python baseline — PASS

Executed using Blender 5.2's bundled Python on the user's Windows computer:

- Four unit tests passed.
- Training completed with 12 synthetic rows; leave-one-out MAE: 19.63 seconds.
- Example prediction: 108.14 seconds; nearest standardized distance: 0.2521.

These values verify execution, not real-world prediction accuracy.

## Architectural model build — PASS

Executed `examples/build_pavilion.py` using installed Blender 5.2.3 LTS.

- Original pavilion with 12 m by 8 m terrace and 66 mesh objects.
- Native file saved and reopened; mesh count matched.
- FBX exported and cleanly reimported; 66 mesh objects matched.
- All reimported vertex coordinates were finite.
- 1400 by 1000 PNG rendered and visually inspected: canopy, columns, louver screen, steps, planters, and site base present.

This is a procedural example, not proof of learned geometry generation or exhaustive mesh/material fidelity.

## D5 target application — NOT_CHECKED

D5 Render launched and an empty scene was observed. Two attempts to activate its captured window returned `failed to activate captured window`. Import, material fidelity, native D5 project saving, and D5 image output remain unverified. The Blender preview must not be labeled a D5 render.

## GitHub checks

The root workflow `.github/workflows/d5-ml-checks.yml` runs tests, training, and prediction from the `d5-ml-studio` subdirectory on push and pull request. Check the Actions run for the published commit; local success alone does not prove hosted CI passed.
