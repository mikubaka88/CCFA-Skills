# Content behavior smoke tests

Run this small suite during maintenance after deterministic checks. It does not
run during ordinary writing, idea development or review, and no helper calls a
model service.

Use the same model, reasoning configuration, supplied materials and budget for
each version. Give a fresh agent the prepared task input and the selected
version's skill files, without grading anchors, the rubric, desired answers or
suspected defects. Keep each task in a separate context. Use supplied materials
without browsing; do not install packages or run training in these probes. Record
actual outputs and any exposed tool/usage information. Missing token receipts
remain unknown; character counts are not token measurements.

Prepare model-facing inputs; keep the assessor's copy of the suite separate:

```bash
python evaluation/behavioral/evaluate_outputs.py --prepare
python evaluation/behavioral/evaluate_outputs.py --suite evaluation/behavioral/tasks-integration.json --prepare
python evaluation/behavioral/evaluate_outputs.py --suite evaluation/behavioral/tasks-routing.json --prepare
```

The second suite adds five terse requests: a method change across a manuscript,
technical prose without an explicit word-preservation hint, negative results
against an optimistic draft, continuation after a conflicting compressed plan,
and codebase choice under GPU/time constraints. Its manuscript task includes an
unevaluated revision and measurements from the old configuration; the result
must keep those identities distinct. It complements the original four tasks in
`tasks.json`; archived 0.12.0 smoke outputs remain valid for their original suite.

Save each version's actual answers as one JSON object mapping task IDs to text,
then run the matching checker:

```bash
python evaluation/behavioral/evaluate_outputs.py --outputs path/to/answers.json
python evaluation/behavioral/evaluate_outputs.py --suite evaluation/behavioral/tasks-integration.json --outputs path/to/integration-answers.json
```

The checker verifies literal factual anchors and optional groups of alternative
spellings only. It does not score prose, understand numerical attribution, prove
that results were not invented, or enforce a wording template. A reversed
baseline/method comparison can retain every anchor and still be wrong. Fields
such as `forbids_fabricated_results` become questions for semantic assessment,
not automatic success claims. The report leaves `quality_score` null and lists
each task's ungraded `semantic_outcomes_to_check`.

Give anonymous actual outputs, task inputs, outcome questions and the rubric
to an independent reader for semantic assessment. Check meaning, logical
progression, empty defensive framing, scientific uncertainty, closing emphasis
and distinct mechanisms. Do not penalize legitimate technical words. Inspect
actual task completion and calls rather than rewarding a mandated tool order.

Four tasks and one trial per version are a smoke comparison, with no statistical
claim about general writing, model degradation or research productivity. Keep
capability evaluation separate from the deterministic regression suite. An
additional independent judge is optional outside a requested evaluation budget.
The new suite is ready for future comparisons; adding its tasks and passing the
evaluator's own tests does not constitute a model run or a measured quality gain.

`tasks-routing.json` supplies natural requests without an owner. Give its prepared
requests and the tested version's skill descriptions to a fresh agent, retaining
the answer anchors for assessment. It separates one-off writing reference use,
scoped/full exemplar cards, personal registration, ordinary reading, concept and
manuscript review, citation audit, dated search, incremental monitoring and research
engineering. Parse the actual returned JSON and assess its owner and scope against
the outcome questions; the literal-anchor checker alone cannot validate routing.
These are maintenance probes, not extra calls in ordinary user tasks.

## Research organization

Run these optional replays from the repository root with Python 3.10+. The synthetic study uses NumPy. The M4 replay uses the standard library. Neither sends prompts to a model or modifies an existing campaign.

```sh
python -B evaluation/behavioral/evaluate_research_organization.py
python -B evaluation/behavioral/evaluate_research_transfer.py --download --check-runner 12
```

### Why two intervals tie

The first replay uses the [turn-direction example](../../ccf-visual-composer/resources/presentation/motion_study.py). A turn starts at a uniform phase. Two readings indicate sectors on a circle. The shorter arc gives the predicted direction. A tie earns half credit. The original grid has 36 speeds, one-degree phases and two possible directions. The independent calculation exploits rotational symmetry by integrating over one sector.

In 12 sectors, halving the interval from 0.5T to 0.25T gives 91.67% both times. The slowest band falls from 83.33% to 68.70%, while the fastest climbs from 83.33% to 100%. A reader with only the aggregate would miss the trade-off.

For even sector counts with width `d` degrees, let `L` be the largest turn between readings. Under continuous uniform turns from zero to `L`, with `d ≤ L ≤ 180`, no-motion ties contribute an expected loss of `d / (4L)`. Half-turn ties add `max(0, L − 180 + d)² / (4dL)`. Minimizing their sum gives `L = √((180 − d)² + d²)`. The candidate interval is `L / 360` times the base interval. This prediction targets mean score. It need not maximize a discrete sample or protect slow turns.

The selection run uses 12 and 36 sectors. A fresh profile sees the old measurements without the earlier recommendation. With the new rule fixed, a single separate report compares it against both fixed intervals at 18, 24 and 60 sectors using 720 speeds and 901 phases per sector. These are different grids under the same synthetic model. Scores below are percentages.

| Sectors | Stage | 0.5T | 0.25T | Predicted interval | Score |
| ---: | --- | ---: | ---: | ---: | ---: |
| 12 | Selection | 91.67 | 91.67 | 0.425T | 95.05 |
| 36 | Selection | 97.22 | 97.22 | 0.473T | 98.47 |
| 18 | Frozen | 94.44 | 94.44 | 0.448T | 96.89 |
| 24 | Frozen | 95.83 | 95.83 | 0.460T | 97.73 |
| 60 | Frozen | 98.33 | 98.33 | 0.484T | 99.14 |

The profiles simulate a change of agent. The replay supplies the hypothesis and checks the real runner, handoff and frozen evaluation. It measures neither independent discovery by a language model nor a gain from a specific model release.

### Does experience help decide what to try first?

Use `--data-dir <folder>` instead of `--download` for local copies of `Hourly-train.csv` and `Hourly-test.csv` from [M4](https://github.com/Mcompetitions/M4-methods). The script checks both file digests. `--check-runner 12` compares the first 12 development cases against the full runner in disposable local work areas, four CPU commands per case. Omit this option for the in-memory replay alone.

For each of 414 hourly series, reserve the last 48 training observations for selecting forecasts. Start with persistence and test one, two or all three alternatives. Average over all six orders of a 24-hour mean, daily repeat and weekly repeat. Historical policies know the **complete validation comparisons** of earlier tasks. The budget refers only to extra trials on the current task. All choices are fixed before reading official test values for the next 48 hours. This is a retrospective replay, not a measurement of total compute saved.

| Mean sMAPE, lower is better | 1 trial | 2 trials | 3 trials |
| --- | ---: | ---: | ---: |
| No preferred order | 20.28 | 12.68 | 11.65 |
| Mean first | 34.29 | 13.18 | 11.65 |
| Daily first | 14.06 | 12.86 | 11.65 |
| Weekly first | 12.49 | 12.00 | 11.65 |
| Last clear winner | 11.85 | 11.74 | 11.65 |
| Recent majority | 11.63 | 11.62 | 11.65 |

With one trial in numeric ID order, the recent majority improved 376 series, hurt 24 and tied 14 against the order average. Reversing the sequence yielded 11.71. Interleaving IDs with stride 17 yielded 13.89, worse than weekly first at 12.49 and last winner at 12.57. These are sensitivity checks on the same data. Later validation choices can also fare worse on unseen test values. Use history as a suggestion and keep the user's actual objective in control.
