"""Compare episode IDs in training and test camera manifests."""

import argparse
import csv
import json
import random
from collections import defaultdict
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
CAMERAS = ("left_high", "left_wrist", "right_high", "right_wrist")
COLUMNS = ("view_id", "batch", "episode_index", "camera", "file_split", "episode_split")


def synthetic(seed=22):
    # Each fictitious camera block enumerates the same 200 episode indices.
    selected_views = set(random.Random(seed).sample(range(800), 160))
    selected_episodes = set(random.Random(seed).sample(range(200), 40))
    for block, camera in enumerate(CAMERAS):
        for episode in range(200):
            yield {
                "view_id": f"V{block * 200 + episode:04d}",
                "batch": "demo",
                "episode_index": str(episode),
                "camera": camera,
                "file_split": "test"
                if block * 200 + episode in selected_views
                else "train",
                "episode_split": "test" if episode in selected_episodes else "train",
            }


def audit(rows, column, expected_cameras=None):
    views = defaultdict(set)
    seen = set()
    splits = {"train": [], "test": []}
    for line, row in enumerate(rows, start=2):
        if None in row or any(
            not (row.get(k) or "").strip()
            for k in ("batch", "episode_index", "camera", column)
        ):
            raise ValueError(f"Missing or misaligned values on line {line}")
        batch, episode, camera, split = (
            row[k].strip() for k in ("batch", "episode_index", "camera", column)
        )
        if split not in splits:
            raise ValueError(f"Expected train or test on line {line}")
        if "view_id" in row:
            view_id = (row.get("view_id") or "").strip()
            if not view_id or view_id in seen:
                raise ValueError(f"Missing or repeated view ID on line {line}")
            seen.add(view_id)
        key = batch, episode
        if camera in views[key]:
            raise ValueError(f"Repeated camera within one episode on line {line}")
        views[key].add(camera)
        splits[split].append(key)
    if not all(splits.values()):
        raise ValueError("Both train and test rows are required")
    if expected_cameras and any(v != set(expected_cameras) for v in views.values()):
        raise ValueError("Camera inventory differs from the requested views")
    train = set(splits["train"])
    test = set(splits["test"])
    return {
        "test_files": len(splits["test"]),
        "train_files": len(splits["train"]),
        "test_episodes": len(test),
        "shared_episodes": len(test & train),
        "affected_test_files": sum(key in train for key in splits["test"]),
    }


def demo():
    rows = list(synthetic())
    results = {k: audit(rows, k, CAMERAS) for k in ("file_split", "episode_split")}
    results["seed"] = 22
    results["expected_affected_files"] = round(
        160 * (1 - comb(159, 3) / comb(799, 3)), 3
    )
    with (HERE / "views.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (HERE / "findings.json").write_text(
        json.dumps(results, indent=2) + "\n", encoding="utf-8"
    )
    return results


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true")
    group.add_argument("--csv", type=Path)
    cli.add_argument("--split", default="split")
    cli.add_argument("--cameras", nargs="+")
    args = cli.parse_args()
    if args.demo:
        print(json.dumps(demo(), indent=2))
        return 0
    try:
        with args.csv.open(newline="", encoding="utf-8-sig") as stream:
            rows = csv.DictReader(stream, strict=True)
            if not rows.fieldnames or len(rows.fieldnames) != len(set(rows.fieldnames)):
                raise ValueError("Missing or duplicate header")
            result = audit(rows, args.split, args.cameras)
    except (ValueError, OSError, csv.Error) as exc:
        cli.error(str(exc))
    print(json.dumps(result, indent=2))
    return int(result["affected_test_files"] > 0)


if __name__ == "__main__":
    raise SystemExit(main())
