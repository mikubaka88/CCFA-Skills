#!/usr/bin/env python3
"""Plan a bounded single-node queue from explicit estimates. No device or filesystem writes."""
from __future__ import annotations

import argparse
from graphlib import TopologicalSorter
import json
from pathlib import Path
import sys


def _integer(value, field, minimum=0):
    if type(value) is not int or value < minimum:
        raise ValueError(f"{field} must be an integer >= {minimum}")
    return value


def _names(values, field):
    if not isinstance(values, list) or not all(isinstance(x, str) and x.strip() for x in values):
        raise ValueError(f"{field} must list nonempty names")
    if len(values) != len(set(values)):
        raise ValueError(f"duplicate name in {field}")
    return set(values)


def _check(record, allowed, what):
    if not isinstance(record, dict) or record.keys() - set(allowed.split()):
        raise ValueError(f"invalid {what} or unknown field, expected only {allowed}")


def _prepare(plan):
    _check(plan, "gpus cpus horizon_min budget_gpu_min jobs completed", "plan")
    devices = plan.get("gpus")
    if not isinstance(devices, dict):
        raise ValueError("gpus maps each available device ID to usable memory in GB")
    _names(list(devices), "device IDs")
    for value in devices.values():
        _integer(value, "usable GB", 1)
    horizon = _integer(plan.get("horizon_min"), "horizon_min", 1)
    cpus = _integer(plan.get("cpus"), "cpus", 1)
    budget = _integer(plan.get("budget_gpu_min", horizon * len(devices)), "budget_gpu_min")
    completed = _names(plan.get("completed", []), "completed")
    if not isinstance(plan.get("jobs"), list):
        raise ValueError("jobs must be a list")
    jobs = {}
    for raw in plan["jobs"]:
        _check(raw, "id minutes gpus gb cpus after locks priority eligible ready_min hold prerequisite_only", "job")
        name = raw.get("id")
        _names([name], "job id")
        if name in completed or name in jobs:
            raise ValueError(f"duplicate or already completed job {name}")
        parents = _names(raw.get("after", []), "after") - completed
        eligible = _names(raw.get("eligible", list(devices)), "eligible")
        if eligible - devices.keys():
            raise ValueError(f"unknown eligible GPU for {name}")
        count = _integer(raw.get("gpus", 1), "gpus")
        reason = raw.get("hold")
        if reason is not None and (not isinstance(reason, str) or not reason.strip()):
            raise ValueError(f"hold for {name} needs a reason")
        minutes = raw.get("minutes")
        if minutes is None:
            reason = reason or "duration unknown"
        else:
            _integer(minutes, "minutes", 1)
        gb = raw.get("gb", 0 if not count else None)
        if not count and ("eligible" in raw or gb is None or gb != 0):
            raise ValueError(f"CPU-only job {name} cannot request GPU memory or IDs")
        if gb is None:
            reason = reason or "GPU memory unknown"
        else:
            _integer(gb, "gb", int(count > 0))
        if type(raw.get("prerequisite_only", False)) is not bool:
            raise ValueError("prerequisite_only must be boolean")
        jobs[name] = dict(prerequisite_only=raw.get("prerequisite_only", False), after=parents, minutes=minutes, gpus=count,
                          eligible=eligible, gb=gb, hold=reason,
                          cpus=_integer(raw.get("cpus", 1), "job cpus", 1),
                          ready=_integer(raw.get("ready_min", 0), "ready_min"),
                          priority=_integer(raw.get("priority", 0), "priority"),
                          locks=_names(raw.get("locks", []), "locks"))
    for name, job in jobs.items():
        if job["after"] - jobs.keys():
            raise ValueError(f"unknown predecessor of {name}")
    return devices, horizon, cpus, budget, jobs


def _slot(job, ready, devices, horizon, cpus, placed):
    """Only a dependency, release or completion can open an earlier free interval."""
    candidates = sorted((devices[d], d) for d in job["eligible"] if devices[d] >= job["gb"])
    if len(candidates) < job["gpus"] or job["cpus"] > cpus:
        return "insufficient eligible devices, memory or CPUs"
    starts = {ready} | {r["end"] for r in placed if r["end"] >= ready}
    for start in sorted(starts):
        end = start + job["minutes"]
        if end > horizon:
            break
        overlap = [r for r in placed if r["start"] < end and r["end"] > start]
        if any(job["locks"].intersection(r["locks"]) for r in overlap):
            continue
        used = {gpu for r in overlap for gpu in r["devices"]}
        free = [gpu for _, gpu in candidates if gpu not in used]
        if len(free) < job["gpus"]:
            continue
        boundaries = {start} | {r["start"] for r in overlap if r["start"] > start}
        if any(job["cpus"] + sum(r["cpus"] for r in overlap
                                 if r["start"] <= t < r["end"]) > cpus for t in boundaries):
            continue
        return dict(start=start, end=end, devices=free[:job["gpus"]], cpus=job["cpus"],
                    locks=sorted(job["locks"]))
    return "no safe slot in this plan's time window"


def schedule(plan):
    """Reserve critical dependencies first, then fill gaps without delaying reservations."""
    devices, horizon, cpus, budget, jobs = _prepare(plan)
    graph = {name: job["after"] for name, job in jobs.items()}
    order = list(TopologicalSorter(graph).static_order())
    goals = [j for j in jobs if not jobs[j]["prerequisite_only"]]
    tiers = sorted({jobs[j]["priority"] for j in goals})
    chains, span, slack = {}, {}, {}
    for name in order:
        job = jobs[name]
        chains[name] = {name}.union(*(chains[p] for p in graph[name]))
        span[name] = (job["minutes"] or 0) + max((span[p] for p in graph[name]), default=0)
        allowed = sum(devices[d] >= (job["gb"] or 0) for d in job["eligible"])
        slack[name] = allowed - job["gpus"] if job["gpus"] else len(devices)

    def place(policy):
        rows, done, deferred = [], {}, {}
        spent = 0

        def key(name):
            scarce = slack[name]
            width = jobs[name]["gpus"]
            minutes = span[name]
            if policy == "scarce":
                return (scarce, -minutes, -width, name)
            if policy == "wide":
                return (-width, scarce, -minutes, name)
            if policy == "short":
                return (minutes, scarce, -width, name)
            return (-minutes, scarce, -width, name)

        for goal in sorted(goals, key=lambda j: (jobs[j]["priority"], key(j))):
            if goal in done:
                continue
            # Reserve the whole chain provisionally. A blocked target cannot elevate
            # an optional prerequisite at the expense of other high-priority work.
            pending = chains[goal] - done.keys()
            trial, ends, charge = [], {}, 0
            while pending:
                name = min((j for j in pending if graph[j].isdisjoint(pending)), key=key)
                pending.remove(name)
                job = jobs[name]
                issue = job["hold"]
                if not issue:
                    charge += job["minutes"] * job["gpus"]
                    if spent + charge > budget:
                        issue = "GPU-minute budget"
                if not issue:
                    ready = max([job["ready"]] + [ends[p] if p in ends else done[p] for p in graph[name]])
                    slot = _slot(job, ready, devices, horizon, cpus, rows + trial)
                    if isinstance(slot, str):
                        issue = slot
                if issue:
                    deferred[goal] = issue if goal == name else f"waiting for {name} ({issue})"
                    break
                trial.append({"id": name, **slot})
                ends[name] = slot["end"]
            else:
                rows.extend(trial)
                done.update(ends)
                spent += charge
                for name in ends:
                    deferred.pop(name, None)
        for name in jobs.keys() - done.keys() - deferred.keys():
            deferred[name] = jobs[name]["hold"] or "no scheduled dependent"
        end = max(done.values(), default=0)
        counts = tuple(sum(jobs[j]["priority"] == level and j in done for j in goals)
                       for level in tiers)
        return (*counts, -end, -spent), {
            "estimated_wall_min": end, "estimated_gpu_min": spent,
            "remaining_gpu_min": budget - spent,
            "window_min": horizon, "deferred": dict(sorted(deferred.items())),
            "schedule": sorted(rows, key=lambda row: (row["start"], row["id"])),
        }

    attempts = (place(policy) for policy in ("critical", "scarce", "wide", "short"))
    selected = max(attempts, key=lambda pair: pair[0])[1]
    selected.update(_capacity(selected["schedule"], jobs, devices, cpus))
    return selected


def _capacity(rows, jobs, devices, cpus):
    """Bounds for the scheduled subset under the supplied costs, not live utilization."""
    use = dict.fromkeys(sorted(devices), 0)
    earliest, lock_minutes = {}, {}
    cpu_minutes = 0
    for row in rows:  # Positive durations put all predecessors earlier in this ordering.
        job = jobs[row["id"]]
        duration = job["minutes"]
        earliest[row["id"]] = duration + max(
            [job["ready"]] + [earliest[p] for p in job["after"]])
        for name in row["devices"]:
            use[name] += duration
        for name in row["locks"]:
            lock_minutes[name] = lock_minutes.get(name, 0) + duration
        cpu_minutes += row["cpus"] * duration
    bounds = {
        "dependencies_and_release": max(earliest.values(), default=0),
        "shared_lock": max(lock_minutes.values(), default=0),
        "cpu_capacity": (cpu_minutes + cpus - 1) // cpus,
        "gpu_capacity": (sum(use.values()) + len(use) - 1) // len(use) if use else 0,
    }
    return {"device_minutes": use, "lower_bounds_min": bounds}


def _unique(pairs):
    data = {}
    for name, value in pairs:
        if name in data:
            raise ValueError(f"duplicate JSON key {name}")
        data[name] = value
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", help="UTF-8 JSON path or - for stdin")
    args = parser.parse_args()
    try:
        source = sys.stdin.buffer.read() if args.plan == "-" else Path(args.plan).read_bytes()
        plan = json.loads(source.decode("utf-8-sig"), object_pairs_hook=_unique)
        sys.stdout.buffer.write((json.dumps(schedule(plan), indent=2, ensure_ascii=False) + "\n").encode())
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
