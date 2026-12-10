"""Score a jsonl file and report PairAcc, Spearman, AUROC, and MAE."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from decisionscore import DecisionScore, auroc, mae, pair_accuracy, pair_accuracy_macro, spearman, spearman_macro
from decisionscore.metrics import grouped
from decisionscore.questions import COVERAGE, FACT_TASK, FAITH, PRESENT, SENTENCE


def load_rows(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if "source" not in row or "summary" not in row or "label" not in row:
                raise SystemExit("each row needs source, summary, and label")
            rows.append(row)
    if not rows:
        raise SystemExit(f"no rows in {path}")
    return rows


def show(name: str, value: float | None) -> None:
    print(f"{name}: {value}" if value is None else f"{name}: {value:.4f}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jsonl", type=Path, required=True)
    parser.add_argument("--model", choices=["ft", "zs"], default="ft")
    parser.add_argument("--zs-name", choices=["d1-ultra", "jev-1.13"], default="d1-ultra")
    parser.add_argument("--task", choices=["faith", "coverage", "sentence", "present"], default="faith")
    parser.add_argument("--device", default="cuda")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    rows = load_rows(args.jsonl)
    scorer = DecisionScore.finetuned(device=args.device) if args.model == "ft" else DecisionScore.zeroshot(args.zs_name)
    sources = [row["source"] for row in rows]
    summaries = [row["summary"] for row in rows]
    if args.task == "coverage":
        instructions = [row.get("instruction") for row in rows]
        if any(item is None for item in instructions):
            raise SystemExit("coverage rows need an instruction field")
        scores = scorer.score(sources, summaries, COVERAGE, instructions)
    elif args.task == "sentence":
        scores = scorer.score(sources, summaries, SENTENCE)
    elif args.task == "present":
        instructions = [row.get("instruction") or FACT_TASK for row in rows]
        scores = scorer.score(sources, summaries, PRESENT, instructions)
    else:
        scores = scorer.score(sources, summaries, FAITH)
    for row, value in zip(rows, scores):
        row["score"] = value
    labels = [float(row["label"]) for row in rows]
    binary = [1.0 if label == 1 else 0.0 for label in labels]
    if any("group" in row for row in rows):
        if any("group" not in row for row in rows):
            raise SystemExit("either every row has group, or none do")
        groups = grouped(rows)
        show("pair_accuracy", pair_accuracy_macro(groups))
        show("spearman", spearman_macro(groups))
    else:
        show("pair_accuracy", pair_accuracy(labels, scores))
        show("spearman", spearman(labels, scores))
    show("auroc", auroc(binary, scores))
    show("mae", mae(labels, scores))
    print(f"n: {len(rows)}")
    if args.out:
        args.out.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")


if __name__ == "__main__":
    main()
