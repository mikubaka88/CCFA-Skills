# Resuming and improving research

Use this when a scientific question outlives one session, a model changes, or the work stops producing new information. The user can ask to continue in ordinary language. Reuse the current project artifacts. Maintain one owner for the argument and give the model discretion over the approach.

## Recover the question first

Start from the current objective, the hard constraints, the strongest observation against the working explanation, and any usable implementation. For discovery, let the model form an account before showing earlier preferences. For a repair, provide the fault and implementation immediately. A user correction or an observed failure belongs in both views.

Example: performance improves with more video frames. The earlier account credits temporal order. A new owner notices that longer inputs also cover more viewpoints. Predict what each account implies for the same views in a different order with time stamps held constant. The experiment designer can check the comparison while the engineer checks the sampling code. Keep the interpretation together. If the sampler duplicates views, resolve that defect before attributing the effect to memory.

## Optional read-only view

For an existing [research loop](autonomous-research.md#sequential-experiment-helper), use the relevant command once at a decision point.

```text
python <orchestrator>/scripts/research_loop.py next --workdir <run> --curve
python <orchestrator>/scripts/research_loop.py next --workdir <run> --fresh
```

`next` returns the current question, remaining allowance and actionable evidence. Resolve pending work before a new run. Repair invalid measurements and diagnose failures at their source. Respect stopped budgets and frozen final evaluations. Suggestions to reconsider an assumption (`reframe`) or assess fit after a model change (`recheck_fit`) are prompts for judgment. A useful negative result can advance the work. `--fresh` keeps measurements and suppresses earlier strategy advice in this view. No records are erased.

`--curve` shows retained quality at successive attempt counts. Failed and repeated runs cost budget. Distinct managed inputs need not represent different scientific ideas. Execution charges exclude unmeasured model and human time. Compare the cost of reaching a chosen quality across matched tasks, including unsuccessful ones. One trajectory cannot establish a scaling law.

## Optional comparison across related development tasks

Use existing evidence only when relevant and allowed. For repeated comparable work, declare a stable family and candidate labels before running. Example `evaluation` inside a [shared campaign](autonomous-research.md#share-a-campaign-allowance-across-contracts):

```json
{
  "split_role": "development",
  "task_set_id": "video-dev-03",
  "task_files": ["splits/03.json"],
  "transfer": {"family": "video-order", "strategies": ["coverage", "order"]}
}
```

Use a different ID and disjoint data per task. Identify the actual split files in `data_files`. Give a candidate `run` its `--strategy coverage --profile agent-v3-tools2` before observing the result. Keep the agent profile specific to the known model snapshot and relevant tools and prompts. Change it when these change. Omit it when unknown. The example labels are placeholders. Never relabel earlier work.

After forming a proposal, the owner may compare it with experience:

```text
python <orchestrator>/scripts/research_loop.py next --workdir <run> --profile agent-v3-tools2 --compare order
```

The current campaign is the only default source. Add `--history studies/earlier/budget.json` only for an authorized campaign in this project. At most 12 prior work areas are inspected for five recent distinct comparisons. A strict majority with at least two clear wins can suggest **trial order only**. The profile, baseline, objectives, command, fixed inputs, environment, metrics, guards, budget and candidate set must agree. Each voting task needs one successful, distinct trial per declared choice. Ties and unclear improvements provide no winner. File identity cannot detect semantic overlap. Check for related examples across splits.

Selection tasks, final data, reused final data and the current split cannot supply a preference. New ideas remain eligible. Never run extra trials just to fill history. A conflicting case or a changed model warrants a fresh comparison. Do not copy old scores into a new study.

Coordination and read-only recovery work with `research_policy_evolution=off`. A new experiment comparing organizational strategies needs [separate scope and budget](autonomous-research.md#optional-research-policy-evolution). Select on independent selection tasks and report frozen final evaluations once. Keep changes local to the project.
