# Evidence Design

Use this file to design CCF-A evidence packages without fabricating results.

## Evidence Principle

Start from the scientific question and competing explanations, then choose the observation that can separate them. Keep the intended capability distinct from its convenient metric: a score can improve through a shortcut while the target failure persists. A diagnostic, counterexample, scaling relation or controlled comparison may be more informative than another module ablation. Use an observed result as an observation, and a planned discriminator as a plan. Each experiment should resolve a relevant question such as:

- Does the method solve the stated problem?
- Why does the mechanism work?
- Is the comparison fair and current?
- Does the result generalize across settings?
- What fails, when, and why, when the question is material to the claimed scope and grounded in observations or a plausible mechanism?
- Can the work be reproduced or audited?
- Does the evidence match the venue's expectations?

## Venue-Family Evidence

These are candidate evidence forms, not mandatory packages. Select only what the contribution, actual claim, or verified venue rule calls for. A venue label alone does not justify every listed experiment.

AI/ML:

- Current and budget-matched comparisons, mechanism tests, evaluation uncertainty and resource scaling where informative.

CV/multimedia/graphics:

- Visual comparison, qualitative failure cases, per-category or hard-case analysis, fair image/video settings, user or perceptual studies when needed.

NLP:

- Data quality, annotation agreement, leakage checks, automatic and human evaluation validity, error taxonomy, ethics, and task assumptions.

DB/KDD/IR:

- Realistic workload, scale, latency, throughput, memory, ranking metrics, indexing or pipeline cost, ablations, and deployment constraints.

Systems/networks/architecture/storage:

- Real bottleneck, implementation detail, end-to-end results, microbenchmarks, sensitivity, overhead, workload variation, operational boundaries.

Security/crypto:

- Threat model, attacker capabilities, adaptive attacks, bypass tests, guarantees, false positives/negatives, disclosure, ethics, and assumptions.

HCI/CSCW/UbiComp:

- Research questions, participants, procedure, tasks, measures, statistics, qualitative coding, triangulation, ethics, and claim scope.

SE/PL/FM:

- Tool benchmarks, real programs, formal statements, proof sketches, soundness/completeness tradeoffs, threats to validity, usability where relevant.

Theory:

- Formal model, theorem statement, proof roadmap, examples, lower/upper-bound relationship, relation to barriers and open problems.

## Comparisons That Can Change The Answer

For a substantive comparative plan, work from the questions below. Keep one compact plan, reusing the team's results and schedule. A table edit, concept review or request for one local control needs only its own scope.

### Which methods set the bar today?

Start with the most relevant primary comparisons **over the rolling 24 months ending on the task's as-of date** and trace back to the field's established anchors. Verify method availability by first public release or the relevant new version, record the date basis and source, and check recent papers' tables, official benchmark protocols, code and checkpoints. A recent paper citing an old model does not make that model new. Use the literature searcher for missing coverage when browsing is allowed. When restricted to supplied sources, identify relevant omissions without inventing names, dates, availability or a current ranking.

Cover the nearest mechanism, a strong contemporary competitor widely used in comparable work, the strongest fair match under the promised resources, and a meaningful classical or deployed reference. One method can fill several roles. Include influential recent families even if an older comparison is easier to run. Give the specific version, reason and route to evidence for each material row. If a strong competitor cannot be run, seek a compatible official result or checkpoint and show what remains open. Do not pad with weak variants or imply superiority over an omitted method.

Group by the actual comparison. Match split, evaluator, access at inference, backbone, pretraining data, resolution, adaptation, tuning and selection budget as the claim requires. Separate a larger system's practical performance from an equal-resource test of the mechanism. Clearly attribute published scores, local evaluations and reruns. Keep incompatible settings apart even when metric names match.

### How far does the result travel?

Build the coverage matrix from the field's usual suite and the claimed uses, including **different tasks as well as different data sources**. For each required capability, map task, benchmark/version, independent origin or shift, split, metric, competitive rows and remaining gap. For a broad method, cover the canonical task, independent conditions where shortcuts change, and transfer tasks with a defined interface. When a mature suite has multiple relevant tasks, account for the full relevant set. Justify omissions by scope or actual blockers, not convenience. Reuse the same trained model across compatible evaluations.

Check overlap of source examples, near duplicates, training contamination, selection exposure and readout compatibility. Several metrics, slices or releases of one sample pool do not establish independent transfer. A new task requiring a trained head is an adaptation study unless the protocol genuinely permits that head. Lock selection and held-out roles before measuring. Preserve per-task results and denominators. Aggregate only under a fixed, meaningful weighting rule with comparable coverage. Do not hide a reversal in an average or let missing tasks improve a rank.

A narrow claim may need depth on one benchmark. A broad claim still needs its missing tasks when resources run out. Distinguish the intended study from the defensible conclusion today.

### What would rule out the other explanation?

For each important mechanism, describe the strongest rival explanation and a setting where their predictions differ. Specify what stays fixed, the intervention, readout and how each outcome changes the next decision. Prefer reanalysis of compatible predictions, matched replacements, null controls or counterfactual inputs to a long removal list. Capacity, additional labels, tuning, data exposure and compute can all explain a gain. Removal tests necessity under the changed configuration. A test-time corruption can measure sensitivity or distribution shift without identifying the training mechanism.

Merge comparisons with the same predictions, controls and decision. Drop an ablation when every plausible outcome leads to the same conclusion. Retain a joint intervention when an interaction is the claim, e.g. compare both factors on/off and the difference of their effects. A sweep belongs only where the response curve, operating point or instability matters. A proof or natural contrast can answer the question without deleting modules.

For example, when a video representation should distinguish event order, compare equal-capacity ordered and order-invariant aggregation using the same frames. Check matched order-sensitive and order-insensitive queries while ruling out time-stamp leakage. A drop after shuffling test inputs alone cannot distinguish reliance on order from sensitivity to corrupted input.

### When would another seed help?

**No automatic seed sweep.** Record the randomness used. Reuse compatible measurements before retraining. For a fixed deterministic model and evaluator, another identical run adds no training evidence. For a first exploratory comparison, a matched run can guide the next decision within that run's scope.

- Identify what varies. Sampling independent test units (or clusters such as source videos), stochastic decoding, timing noise and training randomness answer different questions. Use paired evaluation when identities match. Repeated evaluation, folds or bootstrapping one model do not measure variation across trained models.
- Use independent training repeats for an explicit protocol, a stability or expected-performance claim, or when plausible training variability could reverse a consequential decision. Concentrate them on the affected comparison and include the relevant comparator. Use prior comparable variation, a separate pilot or a justified precision target to choose the plan. Pair conditions where warranted, keep pairs independent across trials, and state what was randomized.
- Freeze the comparison, aggregation, number or valid sequential stopping rule and allowance **before** the confirmatory run. Retain all outcomes, including unfavorable ones. Never run until a win, choose a lucky seed, or repeatedly consult the final test. If the allowance cannot resolve variation, report the observed scope and the remaining uncertainty.

### Where should the next GPU-hour go?

Plan using the [compute schedule](compute-planning.md) when resource choices affect the design. Prioritize uncovered decisions and complementary tasks, reserve final checks, and place independent work in available slots. Spare hardware alone does not create a scientific reason for a run.

## Benchmark Or Dataset Design

For a new benchmark:

```text
Task definition:
Data source:
Annotation or generation process:
Splits:
Metrics:
Baseline suite:
Leakage checks:
Difficulty and diversity:
Human or expert validation:
License and ethics:
Maintenance plan:
```

Benchmark papers should be evaluated as benchmarks, not only as methods. Do not score them as weak because they lack a method, and do not invent adoption claims.

## Check The Claim Coverage

Remove redundant work only after accounting for the scope of each claim. Check the following where applicable.

1. A fair comparison against relevant close and strong baselines when the work makes comparative claims.
2. Mechanism evidence such as an ablation, analysis, or proof when the claim depends on that mechanism.
3. Robustness, generalization, stress, or failure analysis only when it resolves a specific claim or project decision grounded in observations or a plausible mechanism, or satisfies a verified venue requirement.
4. Reproducibility details for the reported method, protocol, or proof as applicable.

For each proposed test, state which claim or decision it resolves, why existing evidence is insufficient, and how materially different outcomes would affect the interpretation or next step. Put this in the existing plan; no separate justification report is needed. If a necessary test is infeasible, identify the remaining evidence gap and feasible alternatives. Adjust a reported conclusion only when its support requires it; a generic checklist or resource constraint alone does not authorize changing the research goal. Keep a proposed mechanism, a planned comparison, and a completed finding distinct, and continue unaffected work.

For reported comparisons and executable changes, apply `../../ccf-humanization/references/experiment-discipline.md`: preserve full-method identity and configuration, label ablations, and separate development smoke checks from scientific evidence. An authorized minimal system or controlled study can answer its own stated question using its actual protocol; it cannot stand in for an unexecuted full-method comparison. This gate does not require executed results before designing an experiment.

## Protocols For Autonomous Research

Use this section only for the experiment stage of an explicitly requested research loop. `ccf-pipeline-orchestrator` owns coordination under [autonomous-research.md](../../ccf-pipeline-orchestrator/references/autonomous-research.md); this skill owns the scientific comparison and interpretation. `ccf-research-engineer` owns the implementation, runnable configuration, baseline reproduction, and training/performance diagnosis needed by that comparison. Reuse available engineering evidence; a concept-only idea review remains outside this stage.

Resolve these items from existing artifacts and authorization, recording only what the next experiment needs:

| Item | Required meaning |
| --- | --- |
| Scientific question | The competing explanations and the observation that would distinguish them. A candidate is a hypothesis, not a predicted success presented as fact. |
| Comparison | Baseline and candidate versions, controlled inputs/resources, metric meaning and direction, material constraints, and the rule for deciding whether a difference matters. Include uncertainty or repeats when they could change that decision. |
| Executable specification | Scientific run conditions from the designer and inspected or supplied command/arguments, working directory, environment, data/split, seed or relevant randomization, output paths, and resource estimate from existing evidence or the research engineer. A missing command or dataset is an execution dependency, not an excuse to invent results. |
| Evidence | Where actual measurements, configurations, logs, and failures will be found, and which subset is needed to interpret the result. Retain enough source evidence to reproduce the comparison without copying whole datasets. |
| Budget and stop | The applicable per-run allowance, stopping conditions, and remaining resources supplied by the orchestrator. Count failed runs, evaluation, retries, and other charged work, not only successful experiments. |

Before a comparable run, keep the evaluation definition separate from editable candidate methods and search strategies. During development, use development evidence to select candidates. Preserve independent evaluation material when available; once its feedback informs optimization, it is no longer an unseen final check. If an evaluator or data definition is demonstrably wrong, correct and version it, then repeat affected baseline and candidate comparisons. Do not weaken a criterion because a candidate failed it.

Read actual feedback before proposing the next action:

| Observation | Interpretation and next action |
| --- | --- |
| Command failed, output missing, or execution identity uncertain | Have the research engineer diagnose the affected dependency or training path. Retry only after a relevant condition changes or a justified transient failure is addressed. This is not evidence against the scientific hypothesis. |
| Data, budget, split, or evaluator differs materially | Mark the comparison invalid or explicitly scoped to the changed setting; repair and rerun affected comparisons before selection. |
| Valid result contradicts the prediction | Record the failed assumption and the observation. Suggest a mechanism or strategy change that predicts something different; do not automatically add another module. |
| Candidate improves a measured dimension but violates a hard constraint | Preserve the measurement, explain the tradeoff, and do not promote it as meeting the original goal. |
| Difference is inconclusive | Identify the smallest additional observation that can distinguish the explanations within the remaining allowance; do not launch a full ablation suite by habit. |
| Comparison supports the candidate under the current contract | Return the supported scope and evidence to the integrating owner for retention or promotion. Distinguish a useful development candidate from a verified publication claim. |

Interpretation may support keeping a candidate for further study, discarding it, branching to a different mechanism, repairing execution, or stopping with a negative/unresolved result. The orchestrator integrates this with the current goal, other constraints, and remaining budget. Do not make one higher metric stand in for the whole research objective, or require every unsuccessful branch to produce a rescue.
