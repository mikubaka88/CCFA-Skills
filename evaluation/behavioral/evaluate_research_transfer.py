#!/usr/bin/env python3
"""Budget-matched, ordered task replay of trial order on M4 Hourly. No model calls.

Runs all permutations of the same three forecasts, with a common persistence
baseline. The transfer rule sees only earlier, complete validation slates.
The official test split is read once all trial orders and choices are fixed.
"""

import argparse
import csv
import hashlib
import importlib.util
import io
import itertools
import json
import math
from pathlib import Path
import statistics
import sys
import tempfile
import urllib.request


ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "ccf-pipeline-orchestrator" / "scripts"
SPLITS = {
    "Train": "ea59b7783573c49077a835ab6465c7d66f1474783360f310988a9a737fbca62f",
    "Test": "71a57fccb15e534d973626ada4fb87febf789e9317715b7cc6dd3b5f90db6f42",
}
HORIZON = 48
STRATEGIES = ("mean24", "daily", "weekly")
ORDERS = tuple(itertools.permutations(STRATEGIES))
POLICIES = ("reset", "mean24_first", "daily_first", "weekly_first", "last_winner", "transfer")


def module(name):
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / (name + ".py"))
    item = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(item)
    return item


def read_data(part, folder):
    name = f"Hourly-{part.lower()}.csv"
    if folder is not None:
        raw = (folder / name).read_bytes()
    else:
        url = f"https://raw.githubusercontent.com/Mcompetitions/M4-methods/master/Dataset/{part}/{name}"
        with urllib.request.urlopen(url, timeout=30) as response:
            raw = response.read(4_000_000)
    if hashlib.sha256(raw).hexdigest() != SPLITS[part]:
        raise ValueError(f"Unexpected {name} contents. Check the official dataset version.")
    rows = csv.reader(io.StringIO(raw.decode("utf-8-sig")))
    next(rows)
    values = {row[0]: [float(v) for v in row[1:] if v] for row in rows}
    if (set(values) != {f"H{i}" for i in range(1, 415)}
            or any(not all(map(math.isfinite, v)) or (len(v) != HORIZON if part == "Test"
                                                     else len(v) < 168 + HORIZON) for v in values.values())):
        raise ValueError("Incomplete hourly task stream")
    return values


def predict(train):
    return {"flat": [train[-1]] * HORIZON,
            "mean24": [statistics.fmean(train[-24:])] * HORIZON,
            "daily": train[-24:] * 2, "weekly": train[-168:-168 + HORIZON]}


def error(actual, predicted):
    return statistics.fmean(200 * abs(x - y) / (abs(x) + abs(y)) if x or y else 0
                            for x, y in zip(actual, predicted, strict=True))


def selection_path(validation, preferred, order):
    ordered = sorted(order, key=lambda s: s != preferred)
    chosen, path = "flat", []
    for strategy in ordered:
        if validation[strategy] < validation[chosen]:
            chosen = strategy
        path.append(chosen)
    return path


def prepare(train, advisor, order):
    """Choose using only earlier development outcomes. No official test labels."""
    winners, plans, slate = [], {}, {}
    for key in order:
        x = train[key]
        validation = {s: error(x[-HORIZON:], y) for s, y in predict(x[:-HORIZON]).items()}
        first = advisor.recent_winner(winners)["preferred"]
        choices = dict(reset=None, mean24_first="mean24", daily_first="daily", weekly_first="weekly",
                       last_winner=winners[-1] if winners else None,
                       transfer=first)
        plans[key] = {name: [selection_path(validation, suggestion, perm) for perm in ORDERS]
                      for name, suggestion in choices.items()}
        selected = selection_path(validation, None, STRATEGIES)[-1]
        winner = selected if selected != "flat" and list(validation.values()).count(validation[selected]) == 1 else None
        winners.append(winner)
        slate[key] = (validation, first, winner)
    return plans, slate


def score(plans, train, test):
    results = {}
    for key, assignments in plans.items():
        errors = {s: error(test[key], y) for s, y in predict(train[key]).items()}
        results[key] = {p: [statistics.fmean(errors[row[i]] for row in rows)
                            for i in range(len(STRATEGIES))] for p, rows in assignments.items()}
    means = {p: [round(statistics.fmean(v[p][i] for v in results.values()), 6)
                 for i in range(len(STRATEGIES))] for p in POLICIES}
    differences = [v["reset"][0] - v["transfer"][0] for v in results.values()]
    return {"tasks": len(results), "matched_mean_smape": means,
            "one_trial_vs_reset": {"better": sum(n > 1e-9 for n in differences),
                                   "worse": sum(n < -1e-9 for n in differences),
                                   "same": sum(abs(n) <= 1e-9 for n in differences)}}


def check_runner(train, slate, count):
    """Run a prefix through the actual event log, subprocess and transfer path."""
    runner = module("research_loop")
    base = ROOT / "ccfa-workfiles" / "skill-maintenance" / "continual-research"
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        root = Path(tmp).resolve()
        (root / "evaluate.py").write_bytes(Path(__file__).read_bytes())
        runner.CAMPAIGN.initialize(root / "budget.json", root, "hourly", 4 * count + 1, 3000)
        for key in list(slate)[:count]:
            validation, first, winner = slate[key]
            work = root / "experiments" / key
            name = key + ".json"
            (root / name).write_text(json.dumps(train[key]), encoding="utf-8")
            candidate = root / "method.txt"
            candidate.write_text("flat", encoding="utf-8")
            contract = {
                "objective": "Forecast the next 48 hourly values",
                "scientific_value": "Assess which pattern is worth checking first",
                "constraints": ["Fixed origin, no future inputs"],
                "editable_files": ["method.txt"], "evaluator_files": ["evaluate.py"],
                "data_files": [name], "command": [sys.executable, "-B", "evaluate.py", "--measure", name, "{metrics}"],
                "metric": {"name": "smape", "direction": "min", "min_delta": 0},
                "budgets": {"max_attempts": 4, "max_seconds": 60, "timeout_seconds": 10},
                "campaign": {"id": "hourly", "record": "budget.json"},
                "evaluation": {"split_role": "development", "task_set_id": key,
                               "transfer": {"family": "hourly", "strategies": list(STRATEGIES)}},
            }
            entry = root / "request.json"
            entry.write_text(json.dumps(contract), encoding="utf-8")
            runner.initialize(root, work, entry)
            runner.run(work, "flat")
            answer = runner.advise(work, profile="fixed-forecast-v1", compare=STRATEGIES[0])
            if answer["transfer"]["preferred"] != first:
                raise RuntimeError(f"Trial-order replay disagreed on {key}: {answer['transfer']}")
            for strategy in STRATEGIES:
                candidate.write_text(strategy, encoding="utf-8")
                result = runner.run(work, strategy, strategy, strategy=strategy, profile="fixed-forecast-v1")["attempt"]
                if result["metric"] != validation[strategy]:
                    raise RuntimeError(f"Validation mismatch on {key}")
                runner.decide(work, strategy, "keep" if result["eligible"] else "discard", "Compare validation sMAPE")
            retained = runner.status(work)["best"]["id"]
            if winner is not None and retained != winner:
                raise RuntimeError(f"Unexpected incumbent on {key}")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--data-dir", type=Path, help="Directory containing the two official Hourly CSVs")
    inputs.add_argument("--download", action="store_true", help="Read verified official M4 data in memory")
    parser.add_argument("--check-runner", type=int, default=0, metavar="N", help="Check N tasks with 4 real CPU runs each")
    args = parser.parse_args()
    if not 0 <= args.check_runner <= 414:
        parser.error("Expected 0 to 414 runner tasks")
    train = read_data("Train", args.data_dir)
    # Numeric ID order is fixed before looking at official results. Reversal
    # is a sensitivity check, not an additional independent dataset.
    ids = [f"H{i}" for i in range(1, 415)]
    advisor = module("research_advisor")
    plans, slate = prepare(train, advisor, ids)
    reverse, _ = prepare(train, advisor, ids[::-1])
    # Deliberately break adjacency as a sensitivity check on related neighbours.
    interleaved, _ = prepare(train, advisor, [ids[(i * 17) % len(ids)] for i in range(len(ids))])
    checked = check_runner(train, slate, args.check_runner) if args.check_runner else 0
    test = read_data("Test", args.data_dir)
    print(json.dumps({"unit": "sMAPE, lower is better", "budget": "candidate trials after a common flat baseline",
                      "forward": score(plans, train, test), "reverse": score(reverse, train, test),
                      "stride17": score(interleaved, train, test),
                      "transfer_orders_used": sum(first is not None for _, first, _ in slate.values()),
                      "runner_tasks_checked": checked}, indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--measure":
        series = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
        method = Path("method.txt").read_text(encoding="utf-8")
        value = error(series[-HORIZON:], predict(series[:-HORIZON])[method])
        with Path(sys.argv[3]).open("x", encoding="utf-8") as out:
            json.dump({"smape": value}, out)
    else:
        main()
