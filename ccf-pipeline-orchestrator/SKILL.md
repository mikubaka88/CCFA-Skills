---
name: ccf-pipeline-orchestrator
description: "Coordinate research stages, gates, artifacts and ccfa.yaml. Use for 任务拆解, 流程规划, project status, end-to-end coordination, autoresearch, 自主科研迭代, 复用实验经验 and 换模型继续研究. Plan or inspect without running experiments unless execution is requested. Research engineer owns implementation and training."
metadata:
  ccf_skill_controls:
    handoff_question_mode: partial
    respect_session_denylists: true
    protect_idea_scope_in_writing: true
    private_material_safety: moderate
    shared_controls: ../ccf-common/references/
---

# CCF Pipeline Orchestrator

## Shared Files And Preflight

Reuse one established task directory, default `ccfa-workfiles/<purpose>/<artifact-id>/`; preserve inputs, update in place, and check UTF-8/Chinese text. Apply [ccf-humanization](../ccf-humanization/SKILL.md) first, then [ccf-common](../ccf-common/SKILL.md) before every task. Reuse applicable active rules; refresh changed or lost ones. Common's artifact and **PARTIAL** handoff contracts govern naming, cleanup and necessary contributions under one owner. Preserve the metadata controls; do not duplicate intake or reports.

## Core Rule

Own the result across the requested stages. Work back from the decision the user needs. Identify the scientific question that holds the work together, what could change the answer and the earliest unresolved prerequisite. Let the model choose the route. A missing detail holds only its dependents. For a plan, deliver the plan. For authorized execution, carry the work through integration and verification.

Use [organization and handoffs](../ccf-common/references/handoff-modes.md#organize-around-the-decision) when work crosses owners. Share decision-changing facts as they arrive. If a shared assumption keeps moving, bring that reasoning back together. Preserve user corrections and validated work.

For explicitly authorized autonomous research, use [autonomous-research.md](references/autonomous-research.md). Ask the scientific owners for the missing contribution, including actual engineering and execution where needed. During continuation or an agent change, [recover facts and compare experience](references/research-learning.md). Give the model room to propose a better direction before disclosing prior preferences. Research may change project-owned code and strategies within scope. Ordinary planning, writing and concept review start no experiments.

## Workflow

1. Identify target venue when relevant, current stage, available artifacts, constraints, deadline pressure, and the user's immediate goal. Distinguish a requested plan, a bounded specialist task, and autonomous research. For the latter, establish its per-run execution contract and remaining budget through `references/autonomous-research.md`; missing execution inputs block only the dependent run, not hypothesis development or preparation.
2. Read `ccfa.yaml` when available; if absent, continue with supplied artifacts. Do not require setup or create project state merely to route work; disclose its absence only when it limits requested tracking.
3. Only when an unresolved project decision needs it, consult the relevant section of `references/workflow-planning/intake-protocol.md`, `approach-options.md`, and `design-brief-template.md`.
4. Decide what can proceed now. Keep a connected argument with one owner. Let independent work proceed when its inputs are ready. Only delegate when allowed and useful. Use specialist guidance directly for tightly coupled decisions. Coordinate mixed outputs through their common scientific inputs, including source versions, measured cells and definitions.
5. Resolve the most consequential disagreement first. Compare the competing explanations against a case that separates them. A fault in code goes back to engineering. A reliable reversal of a result goes back to the interpretation. Change the mechanism when justified. On an explicit change of goal or context loss, reconcile against the latest request and actual evidence via [continuity.md](../ccf-common/references/continuity.md).
6. Check affected claims and exports together. For example, a corrected row may change the result paragraph, table and demo, leaving the method diagram untouched. Apply the [experiment artifact lifecycle](../ccf-common/references/artifact-contracts.md#experiment-planning-and-run-artifacts) at run transitions. Close the task when the requested outputs and applicable checks are complete. Report any remaining blocker precisely.

## Adaptive Output Contract

Lead with the requested result. A plan should explain which decision matters, what can proceed now and what observation would change the route. Keep coordination details internal unless the user needs them. Use the full structure below only for an explicit coordination report.

For autonomous research, deliver the best supported result or precise unresolved outcome, the mechanisms tried and decision-changing observations, retained artifact/evidence paths, observed resource use, and the stopping reason. Distinguish a completed bounded campaign from a demonstrated scientific claim; a campaign may establish a negative result or leave the goal unresolved. Use the existing task record rather than a report per candidate.

```text
Project goal:
Current stage:
Known artifacts:
Missing artifacts:
Gate decision:
Next owner skill:
Handoff packet:
ccfa.yaml update:
Risks / blockers:
```

## References

- `references/autonomous-research.md`: explicitly requested scientific iteration, execution contracts, strategy updates, evidence-based selection, and recovery.
- `references/workflow-planning/`: project intake, approach comparison, and design briefs when ordinary planning needs them.
