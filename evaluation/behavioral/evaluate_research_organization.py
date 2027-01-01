#!/usr/bin/env python3
"""A synthetic handoff across a changed interpretation, selection and final reporting.

The agent profiles are test labels. The new hypothesis is supplied explicitly.
No language model, additional service, or retained experiment directory is needed.
"""
import json
import math
from pathlib import Path
import sys
import tempfile

import numpy as np


def measure(n, gap, steps, phases):
    """Score both signs from two quantized bearings. Average over one whole sector."""
    angle = (np.arange(steps) + .5) * (360 / steps)
    width = 360 / n
    samples = int(width) if phases == "degree" else phases
    offset = (np.arange(samples) + .5) * (width / samples)
    turn = angle[:, None] * gap
    score = np.zeros(steps)
    for sign in (-1, 1):
        cells = np.floor((offset + sign * turn) / width) % n
        tie = (cells == 0) | (2 * cells == n)
        correct = (2 * cells < n) == (sign > 0)
        score += 50 * np.where(tie, .5, correct).mean(axis=1)
    return [float(part.mean()) for part in np.split(score, 4)]


def evaluate(data_path, destination):
    data = json.loads(Path(data_path).read_text(encoding="utf-8"))
    method = Path("interval.txt").read_text(encoding="utf-8")
    scores = {}
    for n in data["sectors"]:
        # At constant speed with uniform angles, balance immobility and half-turn ambiguity.
        # For a sector of width d, the optimal maximum turn in [d, 180] is hypot(180-d, d).
        gap = math.hypot(.5 - 1 / n, 1 / n) if method == "balance" else float(method)
        parts = measure(n, gap, data["steps"], data["phases"])
        row = {"gap": gap, "bands": parts, "mean": sum(parts) / 4}
        if data["controls"]:
            for label, value in (("half", .5), ("quarter", .25)):
                row[label] = sum(measure(n, value, data["steps"], data["phases"])) / 4
        scores[str(n)] = row
    mean = sum(r["mean"] for r in scores.values()) / len(scores)
    with Path(destination).open("x", encoding="utf-8") as file:
        json.dump({"score": mean, "scores": scores}, file)


def replay(root, runner):
    (root / "evaluate.py").write_bytes(Path(__file__).read_bytes())
    choice = root / "interval.txt"
    choice.write_text("0.5", encoding="utf-8")
    runner.CAMPAIGN.initialize(root / "budget.json", root, "turn", 4, 180)
    entry = root / "request.json"
    # Freeze both grids, controls and comparisons before observing any scores.
    for name, config in {
        "selection": dict(sectors=[12, 36], steps=36, phases="degree", controls=False),
        "final": dict(sectors=[18, 24, 60], steps=720, phases=901, controls=True)
    }.items():
        (root / (name + ".json")).write_text(json.dumps(config), encoding="utf-8")

    def start(role, frozen=None):
        data = role + ".json"
        assessment = {"split_role": role, "task_set_id": role}
        if frozen:
            assessment["frozen_candidate"] = {"workdir": "selection", "candidate_id": frozen}
        contract = {
            "objective": "Infer turn direction from two readings",
            "scientific_value": "Explain why shorter intervals can also lose information",
            "constraints": ["Uniform angular rates and starting phases", "Half credit for ambiguity"],
            "editable_files": ["interval.txt"], "evaluator_files": ["evaluate.py"], "data_files": [data],
            "command": [sys.executable, "-B", "evaluate.py", "--measure", data, "{metrics}"],
            "metric": {"name": "score", "direction": "max", "min_delta": .01},
            "budgets": {"max_attempts": 3, "max_seconds": 120, "timeout_seconds": 35},
            "campaign": {"id": "turn", "record": "budget.json"}, "evaluation": assessment,
        }
        entry.write_text(json.dumps(contract), encoding="utf-8")
        directory = root / role
        runner.initialize(root, directory, entry)
        return directory

    runs = {}
    def measure_once(directory, name, **kwargs):
        result = runner.run(directory, name, **kwargs)["attempt"]
        if result["outcome"] != "ok":
            raise RuntimeError(f"Unexpected run outcome: {result['outcome']}")
        runs[name] = json.loads((directory / result["metrics"]).read_bytes())
        return result

    work = start("selection")
    measure_once(work, "half")
    choice.write_text("0.25", encoding="utf-8")
    quarter = measure_once(work, "quarter", hypothesis="Shorter intervals improve accuracy",
                           strategy="shorten", profile="fixture-A")
    if quarter["eligible"]:
        raise RuntimeError("Expected offsetting fast and slow effects")
    runner.decide(work, "quarter", "discard", "The aggregate does not improve")
    runner.note(work, "quarter", "negative_result", "Fast and slow turns respond differently",
                "Look at both ends of the angular range", [quarter["metrics"]])
    fresh = runner.advise(work, profile="fixture-B")
    if fresh["action"] != "recheck_fit" or "host_interpretation" in fresh["contrast"]:
        raise RuntimeError("Lost the evidence or exposed an old answer during a profile change")
    choice.write_text("balance", encoding="utf-8")
    candidate = measure_once(work, "balance", hypothesis="Balance both ambiguous ranges",
                             strategy="both-ends", profile="fixture-B")
    if not candidate["eligible"]:
        raise RuntimeError("Expected improvement on the selection grid")
    runner.decide(work, "balance", "keep", "A higher mean with both sector widths")
    selected = runner.advise(work, curve=True)
    final = start("final", candidate["candidate_id"])
    result = measure_once(final, "frozen")
    report = runner.advise(final)
    if report["action"] != "report_only" or result["status"] != "reported":
        raise RuntimeError("Final results must remain report-only")
    return {"synthetic": True, "profiles": "simulated", "handoff": fresh["action"],
            "selection": selected["progress"], "final": report["action"], "runs": runs}


def main():
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root / "ccf-pipeline-orchestrator" / "scripts"))
    import research_loop
    parent = root / "ccfa-workfiles" / "skill-maintenance" / "continual-research"
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent) as tmp:
        print(json.dumps(replay(Path(tmp).resolve(), research_loop), indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "--measure":
        evaluate(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 1:
        main()
    else:
        raise SystemExit("Run the replay without arguments.")
