"""Offline scheduling regression tests. No GPU, subprocess or training required."""
import itertools
import json
from pathlib import Path
import unittest

from plan_compute import schedule


def queue(*jobs, **options):
    return schedule(dict({"gpus": {"A": 16, "B": 40}, "horizon_min": 100,
                          "cpus": 8, "jobs": list(jobs)}, **options))


def job(name, duration=15, **opts):
    return {"id": name, "minutes": duration, "gb": 10, **opts}


class TestSchedule(unittest.TestCase):
    def test_plan_in_guide(self):
        md = Path(__file__).parents[1] / "references/compute-planning.md"
        plan = json.loads(md.read_text(encoding="utf-8").split("```json")[1].split("```")[0])
        result = schedule(plan)
        self.assertEqual(result["estimated_wall_min"], 280)
        self.assertEqual(result["estimated_gpu_min"], 870)
        self.assertEqual(set(result["deferred"]), {"extra"})
        self.assertEqual(result["schedule"][-1]["devices"], [])
        self.assertEqual(result["lower_bounds_min"]["dependencies_and_release"], 280)
        self.assertEqual(result["lower_bounds_min"]["gpu_capacity"], 218)
        self.assertEqual(sum(result["device_minutes"].values()), 870)

    def test_bounds_exclude_blocked_work_and_account_for_release(self):
        cpu = {"gpus": 0, "cpus": 2, "locks": ["cache"], "ready_min": 5}
        out = queue(dict(cpu, id="x", minutes=20), dict(cpu, id="y", minutes=12),
                    dict(cpu, id="park", minutes=99, hold="awaiting access"), gpus={}, cpus=2)
        self.assertEqual(out["lower_bounds_min"], {"gpu_capacity": 0, "cpu_capacity": 32,
                                                   "shared_lock": 32, "dependencies_and_release": 25})
        self.assertEqual(out["device_minutes"], {})
        self.assertEqual(out["estimated_wall_min"], 37)

    def test_critical_reservation_is_not_delayed_by_backfill(self):
        result = queue(job("train", 45, gpus=2, ready_min=35),
                       job("long", 50, priority=2), job("short", 30, priority=2))
        self.assertEqual([(r["id"], r["start"]) for r in result["schedule"]],
                         [("short", 0), ("train", 35)])
        self.assertIn("long", result["deferred"])

    def test_reuse_gang_and_exclusive_output(self):
        result = queue(job("a", 10, after=["features"], locks=["file"]),
                       job("b", 10, gb=35, locks=["file"]),
                       job("c", 15, after=["a", "b"], gpus=2), completed=["features"])
        rows = result["schedule"]
        self.assertEqual([r["end"] for r in rows], [10, 20, 35])
        self.assertEqual(next(r["devices"] for r in rows if r["id"] == "b"), ["B"])
        self.assertEqual(set(rows[-1]["devices"]), {"A", "B"})

    def test_hold_missing_cost_and_overcommit(self):
        result = queue({"id":"cost"}, {"id":"size", "minutes":10},
                       job("held", hold="waiting"), job("blocked", after=["cost"]),
                       job("oom", gb=100), job("ok", 30), job("over", 5, priority=1),
                       budget_gpu_min=30)
        self.assertEqual([r["id"] for r in result["schedule"]], ["ok"])
        self.assertEqual(len(result["deferred"]), 6)
        self.assertEqual(result["remaining_gpu_min"], 0)

    def test_failed_chain_does_not_consume_priority_budget(self):
        for obstacle in ({"id":"x"}, job("x", gb=60), job("x", ready_min=96), job("x", 20)):
            plan = queue(job("optional", 90, priority=9), obstacle,
                         job("final", 10, after=["optional", "x"]),
                         job("main", 60), budget_gpu_min=100)
            self.assertIn("main", [row["id"] for row in plan["schedule"]])
            self.assertNotIn("optional", [row["id"] for row in plan["schedule"]])
        plan = queue(job("staging", 10, prerequisite_only=True), job("model", 30, gb=80,
                     after=["staging"]), job("a", 40))
        self.assertEqual(plan["estimated_gpu_min"], 40)

    def test_single_eligible_device_held_for_constrained_job(self):
        result = queue(job("flexible", 60), job("only", 40, eligible=["A"]),
                       horizon_min=60, budget_gpu_min=100)
        self.assertEqual(result["deferred"], {})
        self.assertEqual(result["estimated_wall_min"], 60)
        self.assertEqual(next(r for r in result["schedule"] if r["id"] == "only")["devices"], ["A"])

    def test_no_silent_coercion(self):
        for bad in [[job("a", 0)], [job("a", 1, gpus=True)], [job("a", eligible=["Z"])],
                    [job("a", after=["a"])], [job("a"), job("a")], [job("a", after=["b"])],
                    [job("x", extra_devices=2)], [job("x", -1)], [job("cpu", gpus=0, gb=None, eligible=["A"])], [job("n", gb=False)]]:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                queue(*bad)

    def test_cpu_and_device_limits_at_every_boundary(self):
        for n, k, m in itertools.product([1, 2], [2, 5, 8], [8, 20, 45]):
            plan = [job("start", 12, cpus=k), job("big", m, gpus=n, after=["start"]),
                    job("small", 22, gb=30, cpus=4), job("final", 23, after=["big"]),
                    {"id":"cpu", "cpus":4, "minutes":11, "gpus":0, "ready_min":5}]
            out = queue(*plan)
            self.assertLessEqual(max(out["lower_bounds_min"].values()), out["estimated_wall_min"])
            self.assertEqual(sum(out["device_minutes"].values()), out["estimated_gpu_min"])
            ends = {r["id"]: r["end"] for r in out["schedule"]}
            costs = {j["id"]: j for j in plan}
            self.assertEqual(ends.keys() | out["deferred"].keys(), set(costs))
            for row in out["schedule"]:
                self.assertLessEqual(row["end"], 100)
                spec = costs[row["id"]]
                for parent in spec.get("after", []):
                    self.assertLessEqual(ends[parent], row["start"])
                self.assertEqual(row["end"] - row["start"], spec["minutes"])
                self.assertEqual(len(row["devices"]), spec.get("gpus", 1))
                active = [r for r in out["schedule"] if r["start"] <= row["start"] < r["end"]]
                ids = [d for r in active for d in r["devices"]]
                self.assertEqual(len(ids), len(set(ids)))
                self.assertLessEqual(sum(r["cpus"] for r in active), 8)


if __name__ == "__main__":
    unittest.main()
