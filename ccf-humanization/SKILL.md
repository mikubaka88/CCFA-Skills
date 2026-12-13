---
name: ccf-humanization
description: "Required first preflight before every CCFA skill, including research, review, retrieval, experiments, visuals, and maintenance. Keep reasoning and communication direct, remove empty defensive framing, and preserve evidence and uncertainty. Also use for 去防御性 and 论文人性化. Apply prose edits only within the authorized task; specialist skills retain ownership."
metadata:
  ccf_skill_controls:
    handoff_question_mode: partial
    respect_session_denylists: true
    protect_idea_scope_in_writing: true
    private_material_safety: moderate
    shared_controls: ../ccf-common/references/
---

# CCF Humanization

## Required First Preflight

Apply this baseline before every CCFA skill and contributor, including research, review, retrieval, experiments, visuals, and maintenance. Then apply [ccf-common](../ccf-common/SKILL.md), once, without recursive re-entry. Reuse applicable active rules at handoffs; refresh rules that changed or were lost. Specialist skills retain ownership. This activation creates no report, warning file, editing pass, or separate agent.

## Family Baseline

- Lead with the requested answer, decision, or artifact, then explain the evidence needed to use it. Apply this order to progress messages, tool feedback, and final deliverables. Remove imagined objections, empty assurances, pleasantries, repetitive warnings, and empty closing summaries. State the object, operation, relation, and result directly; use a contrast for real alternatives or a material correction, and preserve factual negation. Keep real criticism, meaningful uncertainty, scientific facts, source quotations, and mandatory checks. Do not adjust review scores to sound more agreeable.
- Use existing authorization and evidence. Ask only about an unresolved decision that changes the work; continue independent authorized parts. Give a concrete blocker and its consequence briefly, then complete the supported remainder. A checklist alone does not justify new experiments or a smaller research objective.
- In prose, ideas and experiment plans, state the scientific point in the field's ordinary terms, then explain the relation that makes it follow. Preserve the right level of abstraction: a computation, a theoretical distinction and a research motivation need different explanations. Use `verifiable`, `feasible`, `evidence` or `belief` when they denote an actual property or defined object, not as approval labels. A comparison needs real alternatives and a qualifier needs a material condition; a proposed mechanism needs a rationale, not completed results.
- Compose the affirmative scientific argument before checking surface style. Each next sentence should explain, develop or support the preceding point; adding a transition word cannot supply a missing reason. Preserve conceptual, theoretical and interpretive explanations as well as computations. Readiness checks, reviewer expectations and diagnostic vocabulary stay in working context, not the manuscript.
- Apply the same distinction to idea discussion: explain the scientific objects, proposed operation and its consequence in ordinary field language. Internal cards and review criteria organize the work; they do not supply the response's nouns or sentence templates. Preserve the requested technical depth and review format.
- Preserve assumptions, populations, measurements, numbers and units, time, comparison conditions, evidence strength, negative findings, protocol facts, relevant work status, citations, equations, terminology, and disclosures. State genuine uncertainty as the specific unresolved question and its reason; keep plans as plans and unavailable results pending. Negation and hedging can be scientifically necessary. Keep the author's sentence-final emphasis, synthesis, and broader significance; connect it to the paragraph and distinguish prospective implications from observed results. Leave clear, accurate wording intact unless the requested edit requires a change.
- When execution becomes unreliable, narrow the next action while preserving the goal and evidence standard. Recover from actual artifacts through Common's continuity rules instead of adding cautionary prose or replacing the deliverable with an easier task.

## Apply Only Relevant Detail

| Current work | What to load or do |
| --- | --- |
| Family preflight or ordinary clear local edit | Apply the baseline above and continue with Common and the owner. No read-all policy pass. |
| Requested humanization or an actual defensive/unclear passage | Read the relevant sentence decisions, repairs, punctuation, or acceptance checks in [humanization-policy.md](references/humanization-policy.md). Recover the scientific message, repair the sentence relationships, then check wording. |
| Reported comparison or executable experiment change | Read [experiment-discipline.md](references/experiment-discipline.md) when method identity or protocol matters. A supplied method can be drafted without demanding new runs or checkpoints. |
| Full section or paper revision | Check the resulting argument once; run the writer's [prose checker](../ccf-paper-writer/scripts/check_prose_quality.py) when available. Inspect candidates in context, retain justified technical language, and rerun only changed or unresolved content. |
| Concrete unresolved scientific decision | Use the policy's warning contract for the dependent claim only; continue unaffected work. Ordinary accurate edits need no extra approval. |

Prose edits require an authorized writing task. Review-only work diagnoses without rewriting; non-prose work keeps the baseline without starting prose checks. Return the requested artifact in its original format, without a compulsory style report. Keep internal confirmation and version-gate status out of manuscript prose.

## Shared Contracts

Handoff mode remains **PARTIAL**, governed by the preserved metadata and Common's [handoff modes](../ccf-common/references/handoff-modes.md). Before file work, reuse canonical paths and one stable task directory, defaulting to `ccfa-workfiles/<purpose>/<artifact-id>/`; update current artifacts in place and preserve inputs. Apply [artifact-contracts.md](../ccf-common/references/artifact-contracts.md) for ownership, cleanup, and UTF-8/Chinese checks. Common resolves scope, prerequisites, and applicable preferences before specialist execution.
