"""Dependency-free standardized nearest-neighbor regression."""
import csv
import math

FEATURES = ("triangles_millions", "textures_gb", "lights", "output_megapixels")


def vector(row):
    values = [float(row[name]) for name in FEATURES]
    if any(not math.isfinite(v) or v < 0 for v in values) or values[-1] <= 0:
        raise ValueError("Features must be finite and nonnegative; resolution must be positive")
    return values


def load_data(path):
    with open(path, newline="", encoding="utf-8-sig") as stream:
        rows = list(csv.DictReader(stream))
    points = [vector(row) for row in rows]
    targets = [float(row["render_seconds"]) for row in rows]
    if len(rows) < 4:
        raise ValueError("Provide at least four training rows")
    if any(not math.isfinite(y) or y <= 0 for y in targets):
        raise ValueError("Render durations must be finite and positive")
    return points, targets


def fit(points, targets):
    if len(points) < 2 or len(points) != len(targets):
        raise ValueError("Provide at least two matching observations")
    means = [sum(col) / len(points) for col in zip(*points)]
    scales = [max((sum((p[j] - means[j]) ** 2 for p in points) / len(points)) ** 0.5, 1e-9)
              for j in range(len(FEATURES))]
    return {"schema_version": 1, "features": list(FEATURES), "scales": scales,
            "points": points, "targets": targets}


def predict(model, point):
    if model.get("schema_version") != 1 or model.get("features") != list(FEATURES):
        raise ValueError("Unsupported model schema")
    neighbors = sorted((math.sqrt(sum(((a - b) / s) ** 2
                                       for a, b, s in zip(point, p, model["scales"]))), y)
                       for p, y in zip(model["points"], model["targets"]))
    exact = [y for d, y in neighbors if d < 1e-12]
    if exact:
        return sum(exact) / len(exact), 0.0
    nearest = neighbors[:3]
    estimate = sum(y / d for d, y in nearest) / sum(1 / d for d, _ in nearest)
    return estimate, nearest[0][0]


def evaluate(points, targets):
    errors = []
    for i, target in enumerate(targets):
        model = fit(points[:i] + points[i + 1:], targets[:i] + targets[i + 1:])
        estimate, _ = predict(model, points[i])
        errors.append(abs(estimate - target))
    return sum(errors) / len(errors)
