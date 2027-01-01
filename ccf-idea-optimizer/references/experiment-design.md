# Experiment Design

Use this file when the requested idea-development deliverable includes an evidence plan for a CCF-A submission. Concept-only idea assessment does not activate experiment planning.

For dataset or baseline discovery alone, use `ccf-literature-searcher`. For a full plan, benchmark protocol or result table, use `ccf-experiment-designer` with relevant source support. This file is the local lightweight evidence planner for idea optimization.

## Evidence Principle

Design experiments to answer the scientific question, "Does the evidence test the central claim?" Do not add experiments for volume. Every experiment should resolve a specific hypothesis, comparison, mechanism, or material scope question.

When literature is available, start from compatible protocol anchors in the idea-grounding packet. Do not produce a generic benchmark list that is disconnected from the closest work, and do not treat reported public numbers as newly measured results.

## Experiment Matrix

For each major claim, use the applicable fields; omit irrelevant categories rather than filling them with speculative tests:

```text
Claim:
Evidence needed:
Dataset / benchmark / workload / proof / study:
Baselines:
Metrics:
Ablations:
Stress or robustness tests:
Failure analysis:
Scientific question answered:
```

Add two links for each new method claim:

```text
Closest protocol anchor:
Discriminating test: what result would separate the proposed mechanism from the closest alternative?
```

## Pass The Distinction To The Designer

Name the nearest mechanism, the plausible alternative explanation and the observation on which they disagree. If they make the same prediction, revise the diagnostic before proposing runs. Use existing negative or unexpected observations when available, and separate distribution shift from mechanism evidence. A proposed mechanism can stay at the level of a thought experiment.

For a substantive comparison, carry the intended scope and the most relevant current and classical protocol anchors into the designer's [comparison decisions](../../ccf-experiment-designer/references/evidence-design.md#comparisons-that-can-change-the-answer). The designer resolves the rolling two-year comparison set, independent tasks, necessary uncertainty checks and compute plan. Do not independently append a list of seeds, sweeps, module removals or venue-specific tests. A gap in current resources leaves the research objective intact.
