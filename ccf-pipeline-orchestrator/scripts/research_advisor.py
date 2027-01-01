"""Read-only decisions over checked CCFA research observations. No model or storage."""

from collections import Counter


# A deliberately short prior for trial order, never an acceptance threshold.
WINDOW = 5
MAX_SOURCES = 12


def recent_winner(winners):
    """Each position is a different, comparable task. None is an observed tie/miss."""
    recent = winners[-WINDOW:]
    counts = Counter(name for name in recent if name is not None)
    first = counts.most_common(1)
    choice = None
    if first and first[0][1] >= 2 and first[0][1] * 2 > len(recent):
        choice = first[0][0]
    return {"preferred": choice, "tasks": len(recent), "wins": dict(counts),
            "no_unique_win": recent.count(None)}


def winner(contract, baseline, candidates, retained):
    """A complete slate can vote only for a retained, clearly better primary result."""
    direction = 1 if contract["metric"]["direction"] == "max" else -1
    delta = contract["metric"]["min_delta"]
    clean = [item for item in candidates if not item["guard_failures"]]
    if not clean:
        return None
    lead = max(clean, key=lambda item: direction * item["metric"])
    if (lead["id"] != retained or lead["status"] != "kept"
            or direction * (lead["metric"] - baseline["metric"]) <= delta
            or any(direction * (lead["metric"] - item["metric"]) <= delta
                   for item in clean if item is not lead)):
        return None
    return lead["strategy"]


def _short_observation(attempt, facts_only):
    observation = attempt.get("observation") or {}
    item = {"id": attempt["id"], "strategy": attempt.get("strategy"),
            "metric": attempt["metric"], "metrics": attempt["metrics"]}
    if facts_only:
        item.pop("strategy")
        if observation.get("evidence"):
            item["evidence"] = list(observation["evidence"])[:3]
    elif observation:
        item["host_interpretation"] = {
            k: observation[k][:220] for k in ("category", "finding", "next_action")
        }
    else:
        item["hypothesis"] = attempt["hypothesis"][:220]
    return item


def trajectory(attempts, problems, fingerprints, include_curve):
    """Inspect decisions in event order. Keep cost even if a run taught us nothing."""
    costs, observed, kept, stalled, path = 0, set(), None, [], []
    repeats = failures = 0
    first_change = None
    issue = False
    for number, item in enumerate(attempts, 1):
        charge = item.get("budget_charge_seconds")
        costs = costs + charge if costs is not None and charge is not None else None
        fingerprint = fingerprints[item["id"]]
        if item["outcome"] != "ok":
            failures += 1
        elif item["id"] in problems:
            if item["status"] == "kept":
                issue = True
        elif item["kind"] == "replication" or fingerprint in observed:
            repeats += 1
        else:
            observed.add(fingerprint)
            if item["status"] == "discarded" and item["kind"] == "candidate":
                stalled.append(item)
        # A repeated measurement can never be promoted. An ordinary rerun may
        # have a recorded decision, so preserve the actual incumbent trajectory.
        if item["status"] == "kept" and item["id"] not in problems:
            if kept and first_change is None:
                first_change = number
            kept, stalled = item, []
        if include_curve and (number == len(attempts) or number & (number - 1) == 0):
            path.append({"attempts": number, "charged_seconds": costs,
                         "distinct_measured_inputs": len(observed),
                         "retained_metric": None if issue or not kept else kept["metric"]})
    summary = {"charged_attempts": len(attempts), "distinct_measured_inputs": len(observed),
               "repeats": repeats, "failed_or_unusable_runs": failures,
               "first_replacement_at": None if issue else first_change,
               "distinct_discards_since_keep": len(stalled)}
    if include_curve:
        summary["curve"] = path
    return summary, stalled


def plan(state, contract, status, problems, fingerprints, *, profile, fresh, curve):
    """Safety and unfinished work have priority over adaptive suggestions."""
    local = status["budget"]
    budgets = [local]
    if status.get("campaign_budget"):
        budgets.append(status["campaign_budget"])
    remaining = {k: min(b[k] for b in budgets)
                 for k in ("attempts_remaining", "execution_seconds_remaining")}
    pending = status["pending"]
    best = state["attempts"].get(state["best"])
    result = {"event_seq": state["seq"], "objective": state["objective"],
              "constraints": contract["constraints"], "remaining": remaining,
              "metric": contract["metric"], "incumbent": None,
              "action": "propose", "profile": profile}
    for key in ("scientific_value", "metric_guards", "tie_breaker"):
        if contract.get(key):
            result[key] = contract[key]
    if pending:
        result.update(action="resolve_pending", pending=pending, instruction=status["next_action"])
        return result
    if status["integrity"] != "ok":
        result.update(action="repair_evidence", issue=status["integrity"])
        return result
    if contract.get("evaluation", {}).get("split_role") == "final":
        result["action"] = "report_only" if state.get("finalized") else "evaluate_frozen"
        if not state.get("finalized") and min(remaining.values()) <= 0:
            result["action"] = "stop_budget"
        return result
    if best and best["id"] not in problems:
        result["incumbent"] = {k: best[k] for k in ("id", "metric", "metrics", "snapshot")}
    attempts = list(state["attempts"].values())
    result["progress"], stalled = trajectory(attempts, problems, fingerprints, curve)
    if problems:
        result["excluded"] = {"count": len(problems), "recent": list(problems.items())[-3:]}
    if any(a["status"] == "kept" and a["id"] in problems for a in attempts):
        result["action"] = "repair_evidence"
        return result
    if min(remaining.values()) <= 0 or any(b["duration_unknown"] for b in budgets):
        result["action"] = "stop_budget"
        return result
    last = attempts[-1] if attempts else None
    if last and (last["outcome"] != "ok" or last["id"] in problems):
        result.update(action="diagnose", inspect=last["id"], outcome=last["outcome"],
                      reason=problems.get(last["id"], last["outcome"]))
        return result
    if best is None:
        result["action"] = "measure_baseline"
        return result
    last_profile = next((item["profile"] for item in reversed(attempts) if item.get("profile")), None)
    if profile and last_profile and profile != last_profile:
        result["profile_changed"] = True
    if stalled:
        contrary = next((item for item in reversed(stalled)
                         if item.get("observation", {}).get("category") == "negative_result"), stalled[-1])
        result["contrast"] = _short_observation(contrary, fresh or result.get("profile_changed"))
    # This is a prompt to reopen the premise, not a permanent ban on a route.
    # Do not infer local stagnation from a set of different mechanisms.
    if fresh or (len(stalled) >= 2 and stalled[-1].get("strategy")
                 and stalled[-1]["strategy"] == stalled[-2].get("strategy")
                 and stalled[-1].get("profile") == stalled[-2].get("profile") == profile
                 and not any(a.get("observation", {}).get("category") in ("supports_prediction", "negative_result")
                             for a in stalled[-2:])
                 and not result.get("profile_changed")):
        result["action"] = "reframe"
    elif result.get("profile_changed"):
        result["action"] = "recheck_fit"
    return result
