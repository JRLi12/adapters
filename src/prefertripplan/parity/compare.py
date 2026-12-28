"""Compare finished parity runs and draft the parity_experiment.json entry.

Reads WORK/runs/original-N/details.jsonl and WORK/runs/harbor-N/*/verifier/report.json. Both
hold the original evaluator's per-row output, and all metrics are recomputed from it here in
one place. A task without a gradable result is an error, not a zero.

Usage: python parity/compare.py WORK [--output FILE]
"""

import argparse
import datetime
import json
import math
import os
import statistics
from pathlib import Path


def checks(detail: dict, group: str) -> list[bool]:
    return [v[0] for v in (detail.get(group) or {}).values() if v[0] is not None]


def outcomes(detail: dict) -> dict[str, bool]:
    commonsense = bool(detail["commonsense"]) and all(checks(detail, "commonsense"))
    # The evaluator only looks at hard constraints when commonsense allows it.
    hard = bool(detail["hard"]) and all(checks(detail, "hard"))
    preferences = all(p["passed"] for p in detail.get("preferences") or [])
    delivered = bool(detail["delivered"])
    return {
        "Final Pass Rate (incl. Preferences)": commonsense
        and hard
        and preferences
        and delivered,
        "Final Pass Rate": commonsense and hard and delivered,
        "Commonsense Constraint Macro Pass Rate": commonsense,
        "Delivery Rate": delivered,
    }


def load(run: Path, ids: set[int]) -> dict[int, dict[str, bool]]:
    if run.name.startswith("original"):
        details = [json.loads(x) for x in (run / "details.jsonl").open()]
    else:
        details = []
        for path in sorted(run.glob("*/verifier/report.json")):
            report = json.loads(path.read_text())
            # No detail means the plan was missing or crashed the evaluator: undelivered.
            number = int(path.parts[-3].split("__")[0].rsplit("-", 1)[1])
            empty = {
                "id": number,
                "delivered": False,
                "commonsense": None,
                "hard": None,
            }
            details.append(report.get("detail") or empty)
    found = {d["id"]: outcomes(d) for d in details}
    if set(found) != ids or len(details) != len(ids):
        raise SystemExit(f"{run} has {sorted(found)}, expected exactly {sorted(ids)}")
    return found


def summary(rates: list[float]) -> str:
    text = f"{statistics.mean(rates):.1f}"
    if len(rates) > 1:
        # Sample standard error of the mean, as Harbor's parity guide defines it.
        text += f" ± {statistics.stdev(rates) / math.sqrt(len(rates)):.1f}"
    return text + "%"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("work", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    ids = {json.loads(x)["id"] for x in (args.work / "dataset" / "test.jsonl").open()}
    runs = {
        side: [load(p, ids) for p in sorted((args.work / "runs").glob(f"{side}-*"))]
        for side in ("original", "harbor")
    }
    if len(runs["original"]) != len(runs["harbor"]) or not runs["harbor"]:
        raise SystemExit("both sides need the same, non-zero number of runs")

    metrics = []
    for metric in next(iter(runs["harbor"][0].values())):
        rates = {
            side: [100 * statistics.mean(r[i][metric] for i in ids) for r in done]
            for side, done in runs.items()
        }
        per_task = {
            side: {i: statistics.mean(r[i][metric] for r in done) for i in ids}
            for side, done in runs.items()
        }
        mse = statistics.mean(
            (per_task["original"][i] - per_task["harbor"][i]) ** 2 for i in ids
        )
        overlap = max(rates["original"]) >= min(rates["harbor"]) and max(
            rates["harbor"]
        ) >= min(rates["original"])
        metrics.append(
            {
                "benchmark_name": "PreferTripPlan",
                "metric": metric,
                "original": summary(rates["original"]),
                "harbor": summary(rates["harbor"]),
                "original_runs": [round(x, 1) for x in rates["original"]],
                "harbor_runs": [round(x, 1) for x in rates["harbor"]],
            }
        )
        print(
            f"{metric}: original {summary(rates['original'])}, "
            f"harbor {summary(rates['harbor'])}, "
            f"ranges {'overlap' if overlap else 'DO NOT overlap'}, "
            f"per-task MSE {mse:.4f}, "
            f"squared difference of means {(statistics.mean(rates['original']) / 100 - statistics.mean(rates['harbor']) / 100) ** 2:.5f}"
        )
    if args.output:
        entry = {
            "adapter_name": "prefertripplan",
            "agent": "prefertripplan-agentic@2cc9995",
            "model": os.environ.get("PTP_MODEL", "FILL IN"),
            "date": datetime.datetime.now(datetime.UTC).date().isoformat(),
            "adapted_benchmark_size": 217,
            "parity_benchmark_size": len(ids),
            "number_of_runs": len(runs["harbor"]),
            "notes": "FILL IN",
            "original_parity_repo": "https://github.com/UKPLab/arxiv2026-prefertripplan",
            "adapter_pr": [],
            "dataset_pr": [],
            "parity_pr": [],
            "metrics": metrics,
        }
        args.output.write_text(json.dumps([entry], indent=2, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
