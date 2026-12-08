import argparse
import json
from pathlib import Path

from .model import evaluate, fit, load_data, predict, vector


def main():
    parser = argparse.ArgumentParser(description="D5 scene render-time ML baseline")
    commands = parser.add_subparsers(dest="command", required=True)
    train = commands.add_parser("train")
    train.add_argument("--data", required=True, type=Path)
    train.add_argument("--model", required=True, type=Path)
    infer = commands.add_parser("predict")
    infer.add_argument("--model", required=True, type=Path)
    infer.add_argument("--scene", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "train":
            points, targets = load_data(args.data)
            error = evaluate(points, targets)
            model = fit(points, targets)
            args.model.parent.mkdir(parents=True, exist_ok=True)
            args.model.write_text(json.dumps(model, indent=2), encoding="utf-8")
            print(json.dumps({"rows": len(points), "loo_mae_seconds": round(error, 2),
                              "model": str(args.model)}))
        else:
            model = json.loads(args.model.read_text(encoding="utf-8"))
            scene = json.loads(args.scene.read_text(encoding="utf-8"))
            seconds, distance = predict(model, vector(scene))
            print(json.dumps({"estimated_render_seconds": round(seconds, 2),
                              "nearest_training_distance": round(distance, 4)}))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
