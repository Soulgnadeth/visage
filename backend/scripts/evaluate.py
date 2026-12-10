"""T-060: evaluate Visage accuracy on the T-059 evaluation set (NFR-002).

Computes face-detection recall, rank-1 identification accuracy, false-accept
and false-reject rates at the current threshold, plus a threshold sweep.
Evidence is written to `eval/results/t060_evaluation.txt` and
`eval/results/t060_threshold_sweep.csv`.

Metric definitions (count-based; the set has one expected identity list per
test image):
- detection recall = sum(min(detected, expected)) / sum(expected)
- rank-1 accuracy = correctly identified enrolled faces / enrolled ground truth
- false accept = unknown face predicted as some enrolled person
- false reject = enrolled face predicted as Unknown
- wrong label = enrolled face predicted as a different enrolled person

Usage (from the repository root, with the project .venv):
    python backend/scripts/evaluate.py [--threshold 0.45]
"""

import argparse
import csv
import json
import os
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import numpy as np
from PIL import Image

from app.services.face_engine import InsightFaceEngine

DATA_DIR = ROOT_DIR / "eval" / "data"
GROUND_TRUTH = ROOT_DIR / "eval" / "ground_truth.json"
RESULTS_DIR = ROOT_DIR / "eval" / "results"
UNKNOWN = "__unknown__"
SWEEP = [round(0.30 + 0.05 * step, 2) for step in range(10)]


def load_rgb(path: Path) -> Image.Image:
    return Image.open(path).convert("RGB")


def unit(vector: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(vector)
    return vector if norm == 0 else vector / norm


def face_scores(embedding: np.ndarray, gallery: dict) -> dict[str, float]:
    probe = unit(embedding)
    return {
        person: max(float(np.dot(probe, reference)) for reference in refs)
        for person, refs in gallery.items()
    }


def predict(scores: dict[str, float], threshold: float):
    person = max(scores, key=scores.get)
    if scores[person] >= threshold:
        return person, scores[person]
    return None, scores[person]


def evaluate(rows, threshold):
    detected = expected = known = unknown = 0
    correct = wrong = rejected = accepted = 0
    details = []

    for item, scores_list, detected_count in rows:
        gt_faces = item["faces"]
        expected += len(gt_faces)
        detected += detected_count
        gt_counts = Counter(gt_faces)
        gt_known = {
            name: count
            for name, count in gt_counts.items()
            if name != UNKNOWN
        }
        gt_unknown = gt_counts.get(UNKNOWN, 0)
        known += sum(gt_known.values())
        unknown += gt_unknown

        predictions = [predict(scores, threshold) for scores in scores_list]
        predicted_counts = Counter(
            person for person, _ in predictions if person is not None
        )
        correct_image = sum(
            min(count, predicted_counts.get(name, 0))
            for name, count in gt_known.items()
        )
        correct += correct_image
        predicted_known = sum(predicted_counts.values())
        known_here = sum(gt_known.values())
        wrong += max(0, min(predicted_known, known_here) - correct_image)
        rejected += min(
            known_here, sum(1 for person, _ in predictions if person is None)
        )
        if gt_unknown:
            accepted += min(gt_unknown, predicted_known)

        details.append(
            {
                "file": item["file"],
                "expected": gt_faces,
                "detected": detected_count,
                "predictions": predictions,
            }
        )

    recall = 0.0
    if expected:
        recall = (
            sum(
                min(detected_count, len(item["faces"]))
                for item, _, detected_count in rows
            )
            / expected
        )

    return {
        "threshold": threshold,
        "detection_recall": recall,
        "rank1_accuracy": correct / known if known else 0.0,
        "false_accepts": accepted,
        "false_accept_rate": accepted / unknown if unknown else 0.0,
        "false_rejects": rejected,
        "false_reject_rate": rejected / known if known else 0.0,
        "wrong_labels": wrong,
        "wrong_label_rate": wrong / known if known else 0.0,
        "known_faces": known,
        "unknown_faces": unknown,
        "details": details,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=float, default=0.45)
    parser.add_argument("--model", default=os.environ.get("VISAGE_MODEL_NAME", "buffalo_s"))
    args = parser.parse_args()

    ground_truth = json.loads(GROUND_TRUTH.read_text(encoding="utf-8"))
    engine = InsightFaceEngine(model_name=args.model)

    gallery: dict[str, list[np.ndarray]] = {}
    for person, files in ground_truth["gallery"].items():
        references = []
        for filename in files:
            faces = engine.detect_and_embed(load_rgb(DATA_DIR / filename))
            if len(faces) != 1:
                raise SystemExit(
                    f"{filename}: expected 1 face, found {len(faces)}"
                )
            references.append(unit(faces[0].embedding))
        gallery[person] = references
        print(f"gallery {person}: {len(references)} references")

    rows = []
    for item in ground_truth["test_images"]:
        faces = engine.detect_and_embed(load_rgb(DATA_DIR / item["file"]))
        scores_list = [face_scores(face.embedding, gallery) for face in faces]
        rows.append((item, scores_list, len(faces)))
        print(f"test {item['file']}: {len(faces)} faces")

    at_threshold = evaluate(rows, args.threshold)
    sweep = [evaluate(rows, threshold) for threshold in SWEEP]

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    report = RESULTS_DIR / "t060_evaluation.txt"
    csv_path = RESULTS_DIR / "t060_threshold_sweep.csv"

    lines = [
        "Visage — T-060 evaluation (NFR-002)",
        f"Run: {datetime.now(UTC).isoformat(timespec='seconds')}",
        f"Model: {args.model}",
        f"Data: {DATA_DIR}",
        f"Ground truth: {GROUND_TRUTH}",
        "",
        "Gallery:",
    ]
    for person, files in ground_truth["gallery"].items():
        lines.append(f"  {person}: {', '.join(files)}")

    lines += [
        "",
        "Detection:",
        f"  expected faces: {sum(len(item['faces']) for item in ground_truth['test_images'])}",
        f"  detected faces: {sum(count for _, _, count in rows)}",
        f"  detection recall: {at_threshold['detection_recall']:.3f}",
        "",
        f"Identification at threshold {args.threshold:.2f}:",
        f"  enrolled (known) ground-truth faces: {at_threshold['known_faces']}",
        f"  rank-1 accuracy: {at_threshold['rank1_accuracy']:.3f}",
        (
            "  false accepts: "
            f"{at_threshold['false_accepts']} "
            f"({at_threshold['false_accept_rate']:.3f})"
        ),
        (
            "  false rejects: "
            f"{at_threshold['false_rejects']} "
            f"({at_threshold['false_reject_rate']:.3f})"
        ),
        (
            "  wrong labels: "
            f"{at_threshold['wrong_labels']} "
            f"({at_threshold['wrong_label_rate']:.3f})"
        ),
        "",
        "Per image:",
    ]
    for detail in at_threshold["details"]:
        predictions = ", ".join(
            f"{person or 'Unknown'} ({score:.3f})"
            for person, score in detail["predictions"]
        )
        lines.append(
            f"  {detail['file']}: expected {detail['expected']}, "
            f"detected {detail['detected']}, predicted [{predictions}]"
        )

    lines += [
        "",
        "Note: the T-059 set has 7 faces (5 enrolled, 2 not enrolled), so the",
        "reported rates are indicative for this small set, not a guarantee.",
        "",
        "Threshold sweep:",
        (
            "  threshold  rank1_acc  false_accept  false_reject  wrong_label"
        ),
    ]
    for result in sweep:
        lines.append(
            f"  {result['threshold']:.2f}       "
            f"{result['rank1_accuracy']:.3f}      "
            f"{result['false_accepts']}             "
            f"{result['false_rejects']}             "
            f"{result['wrong_labels']}"
        )
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "threshold",
                "rank1_accuracy",
                "false_accepts",
                "false_accept_rate",
                "false_rejects",
                "false_reject_rate",
                "wrong_labels",
                "wrong_label_rate",
            ]
        )
        for result in sweep:
            writer.writerow(
                [
                    result["threshold"],
                    f"{result['rank1_accuracy']:.4f}",
                    result["false_accepts"],
                    f"{result['false_accept_rate']:.4f}",
                    result["false_rejects"],
                    f"{result['false_reject_rate']:.4f}",
                    result["wrong_labels"],
                    f"{result['wrong_label_rate']:.4f}",
                ]
            )

    print(f"\nwrote {report}")
    print(f"wrote {csv_path}")


if __name__ == "__main__":
    main()
