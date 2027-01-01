# Compute planning for a real comparison

Use the current plan and known resource window. For a lightweight single run, a sentence about reuse and cost can suffice. A design request authorizes planning only.

1. **Remove work with no new answer.** Reuse compatible checkpoints, immutable features, splits and predictions. Compute several metrics together, evaluate one checkpoint on all compatible tasks, and share preprocessing where protocol and access match. Keep independent replicas independent. Count evaluation, selection, final checks and data staging. Estimate unknowns from existing comparable logs, or give conditional branches. Never turn an unknown cost into zero.
2. **Find the limiting path.** Note allocated devices per node, usable memory per device including headroom, CPU workers, storage/network throughput, scheduler window and charged device-hours. Reserve time for final evaluation and transfers. One 4-GPU job for two hours consumes eight GPU-hours. Four independent two-hour jobs can consume the same allowance in parallel. Check dependencies and measured scaling before choosing. A large batch, a change of precision or a distributed recipe can change the scientific comparison.
3. **Fill real gaps.** Start the long prerequisites early. Schedule eligible independent controls, evaluations and data preparation around them. Reserve all devices of a distributed job together and avoid moving work that shares a write path, campaign lock, mutable environment or saturated data loader into parallel lanes. Backfill only jobs that finish before a reservation. Plan a common start for matched hardware timing comparisons only if concurrent traffic will not distort them. Return spare capacity when informative work is exhausted.
4. **Reconcile on execution.** The engineer checks the real allocation, profiles steady-state throughput, input wait, peak memory and contention on the first useful work, then updates the remaining queue. Compare useful samples per second and wall time per completed comparison. GPU activity, booked device-minutes and scientific progress differ. Reduce contention if throughput falls. The orchestrator coordinates authorized campaigns, honors the shared allowance and freezes final-selection boundaries. The sequential runner stays serial per workdir.

## Optional offline queue

For several interdependent jobs, pass the existing estimates to `python <designer>/scripts/plan_compute.py plan.json` or use `-` for UTF-8 JSON on stdin. No hardware discovery, execution, scheduler reservations, file creation or automatic repeats. This single-node estimate assumes the declared resources are available over the entire window. Use the native scheduler for multi-node placement, changing allocations or shared GPUs.

```json
{
  "gpus": {"A": 24, "B": 24, "C": 24, "D": 24},
  "cpus": 24, "horizon_min": 480, "budget_gpu_min": 1800,
  "completed": ["compatible-features"],
  "jobs": [
    {"id":"method","minutes":180,"gb":20,"cpus":6,"after":["compatible-features"]},
    {"id":"matched","minutes":180,"gb":20,"cpus":6},
    {"id":"control","minutes":180,"gb":20,"cpus":6},
    {"id":"external","minutes":60,"gb":12,"cpus":3,"locks":["reader"]},
    {"id":"test","after":["method","control","matched"],"minutes":90,"gpus":3,"gb":12,"cpus":9},
    {"id":"summary","after":["test","external"],"minutes":10,"gpus":0,"cpus":2},
    {"id":"extra","hold":"No compatible weights yet"}
  ]
}
```

Use integer minutes (round costs up), usable GB per GPU (round capacity down), and unique job IDs. `completed` means already verified usable prerequisites, never a guess from filenames. Jobs default to one GPU, one CPU and priority 0. Higher numbers mean lower priority. `eligible` can limit device IDs to equivalent hardware. `ready_min` sets the earliest start, `locks` names exclusive shared resources, `after` names required predecessors and `hold` records an unresolved condition. Unknown durations or GPU memory defer a job and its dependents. The optional GPU-minute cap is additional to the wall window.

Read `device_minutes` as booked time per device. The largest entry in `lower_bounds_min` is a lower bound on the wall time of the **scheduled subset** using these estimates. The example needs at least 280 minutes for dependencies and earliest starts, but only 218 by total GPU capacity. Another GPU alone cannot shorten that chain. If CPU capacity or an exclusive lock dominates, investigate preprocessing or the shared writer. A gap above the bound is a clue to inspect placement and constraints, not proof that the gap can be eliminated.

Each goal first reserves its whole unfinished dependency chain. A blocked goal releases those tentative slots. Mark staging work useful only to its consumers with `prerequisite_only: true`. Unmarked jobs have standalone value. Four greedy orderings explore long chains, scarce devices, wide jobs and short jobs. They keep more jobs at each priority level first, then prefer a shorter schedule. Use comparable units of work within a priority. A deferred job can require a different packing or a changed allowance. Inspect the remaining scientific gap even when the proposed queue fits. Check actual success before launching a dependent job. The estimates are neither billing records nor guaranteed speedups.
