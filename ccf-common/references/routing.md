# CCFA Routing

Activate `ccf-humanization` first and `ccf-common` second before any CCFA specialist, including helpers, review, retrieval, visuals, and maintenance. Then route by the user's primary intent and necessary dependencies. These two universal preflights do not imply running every downstream skill.

## Accountable Owner, Collaborative Execution

Choose the person or model responsible for the final decision first. Give it the whole question. Bring in the expertise needed to settle missing inputs, conflicting observations or a real delivery check. Registry links suggest capabilities. They do not prescribe an order, an extra report or a separate agent. Keep the primary owner when borrowing a tool. Transfer ownership when the requested artifact changes.

For a bundle, [organize around the decision](handoff-modes.md#organize-around-the-decision) that connects the outputs. A specialist can resolve an upstream dependency and return its findings without taking over the whole project. Respect exclusions, actual permissions and the session denylist.

Read the requested verb, output and exclusions together. “先不看实验”, “不要跑”, “只写脚本” and “不改正文” constrain the active task. A GPU count, the word “seed”, a negative mention or an attached paper alone starts no extra workflow. For a bundle, reuse the same input versions and prepare independent outputs together. An updated measurement changes its dependent text, marks and frames. A palette or title edit leaves the experimental protocol alone.

Resolve common collisions by the requested deliverable.

- Judge a research concept (“思路审核”, “靠谱吗”, “值得做吗”, “创新够不够”, or mechanism logic) -> `ccf-idea-reviewer`, without requiring scores. Judge manuscript evidence, completeness, writing, or revision readiness -> `ccf-paper-reviewer`. A full PDF can still be input to concept-only review. Idea review excludes experiment assessment by default; manuscript scientific review evaluates the evidence supporting its claims. Develop an idea -> `ccf-idea-optimizer`. A combined request has each deliverable handled by its owner.

- Revised, polished, compressed, or newly drafted prose -> `ccf-paper-writer`; assessment, scoring, issue diagnosis, or version comparison without rewriting -> `ccf-paper-reviewer`. If the request says full review, scientific review, scoring, assessment-only, or no rewrite, choose reviewer.
- Reuse a source's expression for the current passage -> `ccf-paper-writer`, reading only the useful original context. Extract or update a reusable writing exemplar, or register a personal library -> `ccf-paper-to-exemplar`, then return its card and source locations to the writer. A supplied PDF alone does not request exemplar extraction or a full review; ordinary reading or summarization can use the host's document tools directly.
- External source discovery -> `ccf-literature-searcher`; end-to-end manuscript assessment remains `ccf-paper-reviewer`, which may request search only when current evidence is actually needed. Supplied-result evidence schemas and result-table structure belong to `ccf-experiment-designer`, not search.
- A date-limited related-work question still belongs to searcher. A tracked-feed scan, changes since an earlier scan, or a requested recent-overlap watch belongs to `ccf-literature-monitor`. Reuse applicable findings when handing off; temporal keywords alone do not require both workflows.
- Datasets, baselines, metrics, ablations, evidence schemas, and what a result table should contain -> `ccf-experiment-designer`; plotting, styling, layout, rendering, result-table color/readability improvement, or local edits to existing source figures -> `ccf-visual-composer`.

- Poster title, talk outline, narration, captions as text, or demo script only -> `ccf-paper-writer`. A designed academic poster, print PDF, assembled video, or media revision -> `ccf-visual-composer`, with writer copy and designer-checked numbers as needed. A poster-session paper, text about a demo, a video dataset, or a code demo alone does not request those exports. A runnable prototype that integrates research inference or weights goes to `ccf-research-engineer`. Ordinary UI work on an existing service stays with the host. A recording is a separate request.
- Research codebase selection, model implementation, reproduction, training faults, or measured training optimization -> `ccf-research-engineer`. Designer owns scientific comparisons; optimizer owns changes to the research mechanism. Ordinary application coding stays with the host's relevant coding skills.
- For research resumption, comparing prior strategies or switching the agent model mid-study, the orchestrator can inspect existing evidence and suggest the next test without launching it. Fixed repeats under a declared protocol use the designer and engineer. Explicit autonomous research, autoresearch, or an authorized feedback loop that changes the next hypothesis or experiment -> `ccf-pipeline-orchestrator` coordinates the [research loop](../../ccf-pipeline-orchestrator/references/autonomous-research.md). Optimizer develops mechanisms, designer owns the protocol and result interpretation, and research engineer implements and diagnoses authorized runs through host tools. Research strategy may change within the fixed task objective; persistent skill changes remain the forger's responsibility. Concept-only judgment still routes to idea reviewer without experimental requirements.
- `ccf-humanization` is the mandatory first preflight for every CCFA skill; its baseline also applies to planning, retrieval, review, audit, and visuals. Prose rewriting and detailed experiment checks run only when applicable and authorized. It does not take over the specialist's artifact or soften evidence-backed criticism.

The current runtime surface contains 18 installable `ccf-*` skills plus the LaTeX/template reference tree. Removed helper names must not be installed as standalone skills.

## Priority Overlay

The startup order is `ccf-humanization` -> `ccf-common` -> specialist owner/contributors. Read and apply both preflight entries at the start of a task, then reuse them while their rules, scope, and source versions remain applicable. Every transition inherits active preflights; it does not repeat the complete editing or maintenance workflow. Restore missing context after compaction and refresh affected rules after a change. Bootstrap the two shared skills once without recursively invoking each other. Host permissions and explicit user exclusions still take precedence; do not claim an unavailable or disabled preflight ran.

Humanization removes empty self-defense while preserving material facts, rigorous criticism, and calibrated uncertainty. Common establishes scope, routing, evidence, handoffs, and artifact controls. Neither requires another user-visible report or separate agent. For non-prose tasks, apply the baseline without fabricating text to edit. Full-method checks remain conditional on reported comparisons or actual relevant experiment work.

## Canonical Runtime Skills

| Intent | Owning skill | Included modes | Boundary |
| --- | --- | --- | --- |
| First preflight for every CCFA task; keep communication direct, preserve facts and critique, and apply detailed prose/experiment checks when relevant. | `ccf-humanization` | family-preflight, manuscript-humanization, experiment-humanization, warning-only | Does not conceal material evidence, soften valid criticism, fabricate results, take over specialist ownership, or authorize unrequested rewrites. |
| Create project folders, copy/select templates, initialize `ccfa.yaml`. | `ccf-project-scaffolder` | scaffold | Does not create research content. |
| Plan workflow, coordinate stages/gates/handoffs, or run an explicitly requested autonomous research campaign. | `ccf-pipeline-orchestrator` | planning, status, gate, autonomous research | Coordinates host execution and specialists; does not replace scientific owners or start experiments from a plan-only request. |
| Explore, rescue, or turn a rough direction into a problem-gap-insight-method-evidence plan. | `ccf-idea-optimizer` | exploratory idea shaping, rescue routes | Does not rank multiple ideas as the main task. |
| Assess research value, novelty, insight, and mechanism, including natural qualitative judgments without scores. | `ccf-idea-reviewer` | concept assessment, idea scoring/ranking, stage-aware triage | Experiments are outside default scope; development and manuscript evidence review have separate owners. |
| Monitor recent papers, arXiv/OpenReview/venue feeds, labs, competitors, and recurring novelty threats. | `ccf-literature-monitor` | arxiv-watch, venue-watch, novelty-check, trend-scouting, competitor-tracking | Does not replace deep related-work search, citation audit, or final idea scoring. |
| Search literature, prior art, datasets, benchmarks, citation evidence, and opportunity gaps. | `ccf-literature-searcher` | search, screening, opportunity map | Does not audit only already cited papers or act as a final idea kill gate. |
| Design experiment protocols, execution specifications, result-table evidence schemas, and interpret observed comparisons. | `ccf-experiment-designer` | experiment design, iterative protocols, result interpretation, evidence specifications | Preserves real values; orchestrator coordinates autonomous campaigns, visual composer renders results. |
| Select or extend a research codebase, implement a mechanism, reproduce results, diagnose training, or optimize measured performance. | `ccf-research-engineer` | codebase selection, implementation, reproduction, training diagnosis, performance | Preserves the scientific mechanism and comparison conditions; ordinary app coding, protocol design, and campaign coordination have separate owners. |
| Render faithful numerical templates with Python; create/redraw scientific diagrams through prompt preparation, GPT Image generation and same-prompt image refinement. Deliver PNG figures, editable tables, print posters or demo videos as requested. Maintain existing sources locally; no new diagram vector reconstruction. | `ccf-visual-composer` | visual-contract, figure-design, architecture-generation, diagram-refinement, existing-source-edit, python-plotting, table-design, poster, demo-video, layout-integration, render-qa | Does not design experiments, invent results/components, write manuscript prose or perform final submission compliance. |
| Draft, revise, polish, compress, and presentation-adapt paper text. | `ccf-paper-writer` | writing, polishing, compression, venue-aware LaTeX drafting, slides, poster copy, demo scripts, talks and Q&A | Preserves user format for edits; does not run full review or rebuttal. |
| Distill supplied paper sources into reusable writing exemplar cards or register a personal library. | `ccf-paper-to-exemplar` | full-paper or scoped exemplar, personal-library registration | One-off passage adaptation stays with writer; ordinary PDF reading does not create a card. |
| Review manuscripts scientifically and stylistically, including score drift and cross-version comparison with separate relative-progress and absolute-readiness scorecards. | `ccf-paper-reviewer` | scientific review, writing review, format-facing review, version comparison, AC/meta-review | Does not combine the two scorecards, rewrite, rebut, or own the revision ledger. |
| Audit evidence integrity, numbers, figures/tables, and existing citations. | `ccf-integrity-auditor` | claim audit, numeric audit, citation audit | Does not replace review or broad literature search. |
| Check venue rules, LaTeX/PDF package, anonymity, metadata, and artifacts. | `ccf-submission-checker` | venue format, package check, artifact/reproducibility | Does not polish content. |
| Write rebuttals, revision ledgers, response letters, and resubmission plans. | `ccf-rebuttal-writer` | rebuttal, revision ledger, response letter, resubmission | Does not trigger for ordinary writing. |
| Shared preflight for every CCFA task after Humanization; routing, evidence, handoffs, artifact controls, and their maintenance. | `ccf-common` | family-preflight, governance | Does not replace research specialists or run maintenance checks merely because it was activated. |
| Maintain skills, docs, SVG diagrams, routing, validation, and releases. | `ccf-skill-forger` | skill maintenance, docs/SVG maintenance, release validation | Does not do research writing or review. |

## Prerequisites And Cooperation

Before making a dependent claim or building its artifact, identify the inputs and checks that make it trustworthy. Classify each relevant prerequisite as satisfied by applicable evidence, missing, conflicting, or outside the explicit scope. Keep this compact in context or existing project state; no new checklist file is required.

- Reuse a completed prerequisite only when its source, assumptions, coverage, and freshness still support the current decision. A stored summary or file's existence alone does not establish this.
- Resolve missing or conflicting prerequisites through the appropriate skill before treating the dependent conclusion as verified. Continue independent work; use a clearly provisional result when the requested scope allows it. A blocked lookup is not a passed check, and an unknown empirical result cannot be obtained by adding more skills.
- Select a specialist when its contribution can change evidence, design, judgment, presentation, or a material completion check. Ask a concrete question and use its answer. Skip duplicate passes and unrelated stages, not necessary groundwork. Do not impose a fixed skill count or full-family sequence.
- After integrating changes, check affected claims and dependencies. Reopen a check when new evidence, a changed assumption, or an unresolved finding warrants it. Finish when requested outputs and applicable prerequisites/checks are satisfied, or clearly identify the dependent part that remains incomplete.

The following are conditional dependency routes, not a mandatory pipeline:

| Requested outcome | Prerequisite or useful specialist contribution |
| --- | --- |
| Develop or judge an idea | Searcher grounds decisive closest-work/novelty claims when verified evidence is missing. During development, idea reviewer can check an unresolved conceptual weakness and return findings to optimizer. A requested standalone assessment keeps its review format. Concept review does not acquire experiment requirements. |
| Draft or substantially revise a paper | Writer establishes claims, evidence, citations, and relevant venue constraints; uses searcher for missing sources and auditor for unresolved citation/number conflicts. Humanization accompanies prose. Reviewer checks materially changed argument/evidence links before finalizing; a spelling edit does not trigger a full review. |
| Design experiments | Designer covers recent and classical competitors, independent tasks, distinguishing controls, repeat needs and the available compute window. Searcher fills missing external evidence; reviewer can challenge a consequential claim-to-test mismatch. Plans and expected results remain distinct from observations. |
| Implement or optimize research code | Engineer reads the existing code/configuration and preserves user changes. Optimizer resolves a mechanism ambiguity; designer resolves a comparison ambiguity; searcher retrieves missing primary sources. Reuse applicable baseline results. A local fix does not start a new campaign or require complete retraining. |
| Run an autonomous experiment campaign | Orchestrator establishes scope, finite budget, execution inputs, and current run state. Optimizer proposes a distinguishing hypothesis; designer freezes comparable protocols; engineer implements, diagnoses, and runs through available host tools while preserving raw results. Use auditor for a material evidence conflict. Return observations to optimizer for the next decision; do not add a full review after every run. |
| Compose a figure or table | First understand its scientific message, scope, actual objects/relations and reference roles. Reuse the supplied data and an explicitly selected template/specification. For a new/redrawn conceptual diagram, expand P from that understanding, the prompt, references and article; generate G0 with them; refine G0 with the same P. This is one candidate with two required image calls. Numerical figures reuse Python/JSON; local source edits stay local. Resolve only a material scientific gap with its owner. |
| Produce a poster or demo | Visual composer reuses checked plots, copy, clips, timings and source versions. Writer supplies concise wording if needed. Make the actual PDF or video and inspect it. Only new conceptual illustrations need the diagram workflow. A changed number reopens the affected comparison, caption, print and movie shot together. |
| Review a manuscript | Reviewer inspects the required manuscript evidence; searcher resolves consequential novelty gaps, auditor checks decisive numerical/citation conflicts, and designer clarifies consequential protocol ambiguities. Return findings to reviewer without rewriting the paper or proposing an unrequested experiment campaign. |
| Review and revise | Reviewer findings -> writer changes -> affected reviewer/auditor checks. Reuse stable concern IDs and unchanged evidence; do not treat the first revision as verified merely because it was written. |
| Rebuttal or submission readiness | Verify actual changes, results, and applicable current rules through their owners before asserting completion/compliance. Submission checker verifies venue/year/track policy; rebuttal writer integrates verified edits and responses. |

Use the orchestrator when coordinating multiple dependencies, conflicting findings, or project gates materially helps completion; ordinary specialist collaboration needs no extra coordinator. A contributor's output is intermediate to the active task. Its integrating owner must use the evidence and resolve material findings before delivery.

## Merged Capability Map

| Old standalone entry | Current owner | Reason |
| --- | --- | --- |
| `ccf-workflow-planner` | `ccf-pipeline-orchestrator` | Planning and stage routing are one project-control responsibility. |
| `ccf-paper-compressor` | `ccf-paper-writer` | Compression changes manuscript text and must preserve writing scope. |
| `ccf-writing-reviewer` | `ccf-paper-reviewer` | Writing review and scientific review are review modes over the same manuscript. |
| `ccf-citation-auditor` | `ccf-integrity-auditor` | Citation verification is evidence integrity, not broad literature search. |
| `ccf-figure-table-builder` | `ccf-experiment-designer`, then `ccf-visual-composer` | Experiment designer owns evidence design and real result values; visual composer owns publication layout, data plotting, scientific architecture diagrams, captions, existing-source edits and render QA. |
| `ccf-artifact-packager` | `ccf-submission-checker` | Artifact readiness is part of submission package readiness. |
| `ccf-venue-format-guide` | `ccf-submission-checker` | Venue format lookup is a submission/package gate; paper writing still reads venue references. |
| `ccf-resubmission-adapter` | `ccf-rebuttal-writer` | Resubmission follows review-response and revision-ledger ownership. |
| `ccf-paper-presenter` | `ccf-paper-writer` and `ccf-visual-composer` | Writer owns talk and poster text, scripts and Q&A. Visual composer produces posters and demo videos. |
| `ccf-doc-diagram-designer` | `ccf-skill-forger` | Documentation SVGs are repository maintenance, not research workflow. |

## Venue Layer Rule

Venue knowledge is reference material, not venue-specific runtime skills. Use:

- `ccf-paper-writer/references/venue-guides/index.md`
- `ccf-paper-writer/references/venue-guides/<venue>.md`
- `ccf-submission-checker` for venue format, template, page-limit, anonymity, and package questions

For manuscript writing from an idea or research documents, `ccf-paper-writer` establishes content and evidence status before drafting. It uses the requested venue's style, with a disclosed NeurIPS template fallback when needed, but does not impose an initial page budget merely because a venue is named. Content-first drafting, intentional result blanks, alignment, and later fitting follow `ccf-paper-writer/references/materials-to-manuscript.md`. Final policy freshness belongs to `ccf-submission-checker`.

## Smoke Prompts

| Prompt | Expected route |
| --- | --- |
| 去掉防御性写作 / 不要把 warning 注入论文 / 精简重复 smoke / 论文只用确认的完整方法 | `ccf-humanization` |
| 先帮我把论文项目流程和下一步拆清楚 | `ccf-pipeline-orchestrator` |
| 换模型了，接着上次的结果想想还漏了什么，先别跑 | `ccf-pipeline-orchestrator` recovers the current question and observations, then consults the idea optimizer for a fresh explanation. No runs. |
| 数据划分改了，帮我把受影响的论文、海报和视频一起更新 | `ccf-pipeline-orchestrator` traces consumers. Check the corrected measurements first. Keep unaffected artifacts. |
| 围绕这个问题自主迭代实验，最多运行 6 次，每次不超过 60 秒 | `ccf-pipeline-orchestrator` autonomous research, with optimizer and designer contributions |
| 只设计自主科研流程，不要运行实验 | `ccf-pipeline-orchestrator` planning only; no runner |
| 优化一个 NeurIPS idea / 找几个可做方向 / 这个方向还能怎么救 | `ccf-idea-optimizer` |
| 给三个 idea 评分排名 / 这个思路靠谱吗 / 值得做吗 / 创新够不够 | `ccf-idea-reviewer` |
| 这份完整 PDF 只审核心思路，不看实验 | `ccf-idea-reviewer` |
| 想法还很粗糙，先判断逻辑是否成立，不用打分 | `ccf-idea-reviewer` |
| 先判断思路是否值得做，再帮我完善 | `ccf-idea-reviewer`, then `ccf-idea-optimizer` |
| 监控竞品 / 追踪新论文 / 最近有没有类似 idea | `ccf-literature-monitor` |
| 搜索 related work、benchmark 和还有哪些 open gap | `ccf-literature-searcher` |
| 设计对比实验、消融和结果表 | `ccf-experiment-designer` |
| 根据真实结果规划论文图表的数据和证据结构 | `ccf-experiment-designer` |
| 优化图表排版 / 选择论文配色 / 多面板 figure 放正文里 | `ccf-visual-composer` |
| 用 Python 画漂亮数据分析图 / 创造有趣但可信的论文图 | `ccf-visual-composer` |
| 新绘／重绘论文流程图：提示词＋参考图＋文章整理P → GPT Image整图G0 → 同P＋G0微调G1；已有图局部修改沿用原图／原源文件；数值图用Python | `ccf-visual-composer` |
| 把这篇 PDF 做成写作范例 / 添加 exemplar | `ccf-paper-to-exemplar` |
| 润色 introduction 或压缩到页数限制 | `ccf-paper-writer` |
| 根据故事线、任务、benchmark、方法和实验设计写完整初稿，结果留空，先不考虑篇幅 | `ccf-paper-writer` content-first draft; result schema or citation help only as needed; alignment before later compression |
| 只润色海报标题、写视频脚本 | `ccf-paper-writer`, text only |
| 用已有论文图做一张横版 A0 海报和 20 秒无声 demo | `ccf-visual-composer`, poster and demo-video, reuse the same sources |
| 只改表格配色，数字不变 | `ccf-visual-composer`, local edit |
| 四卡八小时怎么安排跨任务对比，先不要开跑 | `ccf-experiment-designer`, schedule only |
| 把论文做成 slides 和 Q&A | `ccf-paper-writer` |
| 完整审稿 / 稿件有什么硬伤 / 结论站得住吗 / 逐段写作评审 | `ccf-paper-reviewer` |
| 对比论文新旧版本、检查复审分数漂移或 moving-target review | `ccf-paper-reviewer` |
| 检查 claim、数字、引用是否一致且有支撑 | `ccf-integrity-auditor` |
| 检查 ACL 2027 短稿页数 | `ccf-submission-checker` |
| NeurIPS page limit / template / anonymity / artifact checklist | `ccf-submission-checker` |
| 根据 R1/R2 写 rebuttal 并维护修改表 | `ccf-rebuttal-writer` |
| 检查 ICML 2027 AI Disclosure | `ccf-submission-checker` |
| 迁移到 ICLR 但不新增实验 | `ccf-rebuttal-writer` |
| 维护 CCFA skill、README、SVG 或 release | `ccf-skill-forger` |
