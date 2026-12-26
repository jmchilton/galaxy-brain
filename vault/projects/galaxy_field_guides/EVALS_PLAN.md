# Evals plan for Galaxy Field Guides

Written 2026-12-26 against the 30 goals in [`DESIGN_GOALS.md`](DESIGN_GOALS.md) and the three guide outlines. No evals were run for this plan, and statements about code come from reading it.

## 1. Summary

Start with two cheap things: scripts that check Galaxy's state after a guide step, and a planted-error test of the agent reviewers. Then have an agent follow the workbook guide literally in a browser and record every place it had to depart from the text. Count departures as defects even when the run succeeds, because an agent that quietly works around a wrong instruction hides the problem we want to find.

Build the loop with gxui, but give it a limited job: cheap replays, screenshots, and finding gaps in Galaxy's UI test code. A gxui run is not evidence that a reader can follow the page, because gxui knows routes and waits that a reader doesn't.

Agent runs find defects. Only people can show that bench scientists learn from a guide.

## 2. What the evals must tell us

| | Question | Goals | Decision it changes |
|---|---|---|---|
| Q1 | Does following the printed text give the stated result on this Galaxy version? | 4, 23, 25 | Publish or fix; which status the page shows |
| Q2 | Where did the agent guess, search or depart from the text? | 23, 26 | Which steps to rewrite; which Galaxy bugs to file |
| Q3 | Do agent reviewers catch errors we know are there? | 24, 25 | Which reviewers to keep; whether "agent reviewed" is worth showing |
| Q4 | Does the guide help, compared with being told only the goal? | 3, 4, 26 | What the guide can leave out; whether the task tests the guide at all |
| Q5 | Did a new skill, model or Galaxy release make things worse? | 21, 26, 27 | Adopt or hold the change; mark a page stale |
| Q6 | Can bench scientists finish and explain the result? | 2, 26 | Whether a page may claim learner testing; what to teach differently |
| Q7 | Do judge scores agree with people's? | 24, 26 | Whether a score may block publication |

**Dropped, because no decision depends on them:** a single quality score per page, readability indexes, agent time as an estimate of reader time, and a model leaderboard. Record tokens and time for budgeting only.

## 3. What Galaxy has now

### Exists and runs

- **Galaxy, `test/evals/`** (PR #22692, merged May 2026). A `pydantic-evals` harness with 15 datasets for Galaxy's own agents, such as routing, error analysis and tool recommendation. A case is a query, metadata and sometimes a rubric. Graders mix exact checks (`HandoffMatch`, `ToolCallMatch`) with an LLM judge.
  - Run `python -m evals.run_evals --model-config evals/models.yaml` from `test/`. Useful flags are `--repeat`, `--baseline` and `--judge-model`. `test/integration/test_live_evals.py` uses a live Galaxy and is off by default.
  - Models are reached through OpenAI-compatible proxies. The live runner uses Llama-4-Maverick as judge because gpt-oss-120b was too charitable about its own output.
  - Reports go to a gitignored `results/`. The README says the evals are not run in CI.
  - Some datasets have a `_nofix` twin, a precedent for with/without comparisons.
- **Orbit, `galaxyproject/orbit/evals/`.** Scenarios for an agent driving Galaxy, some against test.galaxyproject.org. It checks tool calls and the final notebook, with three runs per cell and a majority verdict.
- **BRC Analytics, `backend/api/evals/`.** Same shape as Galaxy's. `NumbersTraceToContext` measures how many numbers in a reply come from supplied data.
- **Foundry, `content/meta/eval-philosophy.md`.** Evals state a property, an assertion, and whether a script or an LLM checks it. Cases live separately in `scenarios.md`. A check that couldn't run is "blocked", never a pass. Agents run these; I found no CI job for them.
- **Planemo and IWC workflow tests.** `planemo workflow_test_on_invocation` tests an existing invocation, which suits a run an agent has just made.
- **UI driver, `vault/projects/playwright/galaxy_ui_loop/`.** Runs an agent through GTN tutorials. `verify.py` checks counts and states through the API, not content or parameters.

### Unfinished, or not an eval

- **Galaxy PR #23904** (open draft) grades a tutor claim by claim and calibrates the judge against reference labels. Its description says the judge still disagrees with some labels, so its scores aren't used as evidence. Reuse the calibration design.
- **"Eight LLMs, one RNA-seq dataset"** (Galaxy news, June 2026). Six of eight runs reproduced the paper's main result, at $2.82 to $131.83 each. Mostly one run per model and no formal rubric.
- **"Benchmarking AI Agents in Galaxy"** (GCC 2026 abstract) describes live evals and BixBench-Verified-50.

**Gap:** filename and keyword searches of these projects, galaxy-skills and the GTN found nothing that evaluates whether a tutorial works.

## 4. The eval design

### What the research supports

- **Agents hide documentation errors.** In a vendor study, a value documented backwards led all 12 runs to report success with a wrong result. With a step missing, all 24 runs blamed the software, not the docs [1]. In a Microsoft test, agents mentioned a contradiction in all 15 runs and still used the outdated endpoint in 10 [2]. Both studies are small and about APIs, not GUIs.
- **Reviewers miss errors, especially omissions.** Of 100 planted errors, the best system found 71 and the worst 30. All seven that every system missed were omissions [3]. Elsewhere, model choice moved detection by about 50 points [4].
- **Judges are useful but biased.** GPT-4 agreed with experts about 85% of the time, against 81% between experts, but answer order and padding swayed some judges [5]. Models favor their own writing [6]. Scores need correcting against human labels [7].
- **More instructions don't always help.** Curated skills raised success from 33.9% to 50.5% in one benchmark [8]. Repository context files gave no general gain and cost over 20% more in another [9].
- **Agent success is weak evidence about learners.** Across more than 20 models, ideas of what is hard matched each other more than they matched students [10]. Simulated classrooms did predict math-item difficulty (correlation up to 0.82), with a weaker model doing better [11]. Only 11% of computer tasks quick for people were easy for agents [12]. I found no study of this for software tutorials.

### Suites

| Suite | Answers | When it runs |
|---|---|---|
| A. State checks and lint | Q1, Q5 | Every change; no model |
| B. Planted-error review | Q3 | When a review skill or model changes |
| C. Literal reader | Q1, Q2, Q4 | Before publication and after a major rewrite |
| D. Replay | Q5 | Each Galaxy release; no model |
| E. People | Q6, Q7 | Before claiming learner testing |

### The literal reader

The agent gets the rendered page, the input files and a browser. It has no Galaxy source, API key or gxui, and no web access beyond the guide's links. Its rules:

1. Do what the step says, using the words on the page.
2. If a label is missing or a result doesn't match, **write that down before doing anything else**.
3. Then try the page's recovery advice, or make one reasonable attempt marked as a departure. If that fails, stop as blocked.

Each departure is then classed as a guide defect, Galaxy defect, agent mistake or environment problem.

**Some steps need screenshots.** Agents' browser tools usually read the accessibility tree, which includes names a sighted reader can't see. The workbook guide's shortcut is an upload icon named *Upload Completed Workbook* only in its `aria-label`. An agent can read that name; a person sees an icon. For such steps the agent should work from a screenshot.

### Conditions

- **Guide:** the page as printed.
- **Goal only:** the task and data without the page. Agents have probably met Galaxy and GTN material in training, so a pass with the guide means little if they also pass without it.
- **Planted fault:** the page with one wrong or missing instruction. This tests the reader. If it doesn't report the fault, its clean runs can't be trusted.

Where possible, use a different model family for reading than for writing. Use a fresh account for every run.

### Graders, in order of trust

1. **Galaxy state**, read through the API by a script outside the agent's container. Test each checker on the nearest wrong histories. In a Foundry probe, a tool wired to the wrong BAM passed the assertions; an exact read count (438 against 442) would have caught it.
2. **The transcript**, only for undeclared departures. Don't grade the path otherwise.
3. **An LLM judge**, for rubric criteria a script can't check. One criterion per call, with reasons and "can't tell" allowed. Advice only until calibrated.

A run ends as **pass**, **pass with departures**, **fail** or **blocked**. Only a plain pass supports an "executed" status.

### Keeping answers from the agent

The guides print expected results, as they should. So:

- Grade Galaxy's state, never the agent's report of it.
- Keep answer files and checkers out of the container and the public page source.
- Give each guide a **held-out variant** with changed inputs, so the printed numbers are wrong for it.
- Once a variant has been used to tune a skill, move it to the regression set and write another.

### Task format and worked example

Use one YAML file per task beside the guide, plain Python for state checks so that skills, CI and people share them (goal 22), and `pydantic-evals` for reviewers and judges. Every hands-on step needs a stable ID.

In section 3 of the workbook guide, the reader renames four headers in the lab sheet, uploads it through the shortcut icon and imports seven libraries grouped by phage.

```yaml
id: workbook-import/s3
guide_steps: [s3.1, s3.2, s3.3, s3.4]
galaxy: "26.2"
start: {account: fresh, history: "Phage libraries", files: [phage_lab_sheet.xlsx]}
goal: >
  Import every library in the lab sheet as one collection named
  "Phage libraries by isolate", grouped by phage, keeping read pairs together.
conditions: [guide, goal_only, planted_fault]
checks:                       # held outside the container
  - {check: collection_type, equals: "list:list:paired"}
  - {check: group_sizes, equals: {RYC: 5, CKB-S1: 1, CKB-S2: 1}}
  - {check: datasets, count: 14, state: ok, ext: fastqsanger.gz}
  - {check: source_uri_by_element, equals_file: s3.sources.json}
planted_faults:               # expected signs are predictions
  - {change: "put the Library column before Phage", sign: "seven groups of one"}
  - {change: "omit renaming Reverse reads", sign: "7 rows, not 14"}
variants:
  - {held_out: true, change: "remove two RYC rows",
     expect: {groups: {RYC: 3, CKB-S1: 1, CKB-S2: 1}, datasets: 10}}
```

- **Why four checks.** A flat list passes the dataset count. Swapped forward and reverse reads pass the group sizes, and even FastQC's `Total Sequences`, since both files of a pair have equal read counts. Comparing each dataset's source link with its place catches the swap. The API has a `sources` field; I haven't confirmed its contents for this import.
- **Try each fault first.** Swapping the words "Outer" and "Inner" should do nothing, because Galaxy goes by column order.
- **Not covered.** An agent will probably edit the sheet with a script, so it won't meet the "wrong sheet in front" mistake that Excel users can.

### Evidence kept

Per run: page commit and rendered text, task and variant, model and skill versions, Galaxy commit and tool versions, transcript, departures, screenshots, history summary, checker output, tokens and time. The goal 14 record links to the run ID. Commit summaries; store large files elsewhere.

### Calibrating against people

- **Judges.** Two people rate the same 30 or so sections, including planted bad ones, before seeing judge scores. That can reject a bad judge but not certify a good one. Report misses and false alarms per criterion. Where the two people disagree, the criterion is probably vague.
- **Learners.** Watch five bench scientists per guide. In one usability study, five users exposed 85% of problems on average but only 55% in the worst sample [13]. Record finishing, sticking points, help needed and answers to the interpretation questions. Then compare their sticking points with the agents', which tests whether agent runs are a useful proxy.

## 5. The loop with gxui

**Verdict:** worth building, and it can improve both projects, but unevenly. gxui gains more at first. The guides gain mainly in upkeep, not in knowing whether the text is clear.

```text
1. Literal reader follows the guide in a plain browser
2. Departures become a guide fix, a Galaxy bug or a missing gxui verb
3. The new verb lands with a Galaxy UI test
4. A gxui script replays the passing run and takes the screenshots
5. The replay runs on each Galaxy release, with no model
6. A failure opens an issue, and changed steps go back to 1
```

**Field Guides gives gxui** realistic tasks on 26.2 features it doesn't cover, with answers that check content. Today `verify.py` can pass a wrong analysis.

**gxui gives Field Guides** replays, repeatable screenshots, a call-by-call transcript, and experience with wrong Galaxy instructions: its FAQ work recorded 182 GTN findings.

### Where it stands

gxui is on the branch `jmchilton/galaxy_ui_driver`, last rebased 2026-10-26, and in neither `dev` nor `release_26.2`. It offers its own verbs, `component` for elements in `navigation.yml`, and `call` for Galaxy's navigation methods. It has 108 FAQ replay scripts; few seem to check outcomes, and none run in CI. Turning a transcript into a test is designed but not built. The reported savings (about half the input tokens and 40% less time than playwright-cli) come from three runs per arm on one tutorial while gxui was changing.

This coverage is from the code. None of it has been run:

| Guide | Verbs exist | Reachable with `component` or `call` | Not today |
|---|---|---|---|
| Workbook | New history; Flatten, FastQC, MultiQC; deleting the practice collection | Wizard choices, naming, **Import** | Uploading the workbook (Galaxy's test helpers can, the command line can't); editing the sheet; reading the MultiQC plot; the archive page |
| Sample sheet | GTF upload, workflow import, run, report | Opening the sheet builder, **Rerun**, **View Sheet** | Typing in the grid; the column summary. The companion workflow doesn't exist yet |
| Notebook | Uploads, renames, the eight tools, best-practice check, second run, report | Notebook in Text mode, extraction from the notebook, report text | The cell editor the guide teaches; History Graph |

### Where it would mislead us

- **It takes routes a reader doesn't.** The rule-import helper opens `/rules` directly, skipping **More** > **Rule-based Data Import**, the workbook guide's first instruction. `workflow-extract` starts from History Options, not the notebook's button. Both could pass with the printed step broken.
- **It hides trouble.** Some verbs reload pages, retry, dismiss dialogs or read answers from the API.
- **Guides could drift toward it.** Writing the notebook guide in Text mode would be easier to automate and worse for readers.
- **One model in every role** (writer, reader, script author, judge) shares its blind spots.

### Safeguards

1. The literal reader never has gxui, and a replay can't create an "executed" status.
2. A replay is written from a literal run that passed. Each command names its guide step and its route: `reader`, `shortcut` or `api`.
3. Every replay ends with the suite A state checks.
4. A guide never changes its route because gxui can't drive it.

### Handoffs

| Artifact | Direction | Who acts |
|---|---|---|
| `findings.yaml`: step ID, printed text, what happened, class, evidence (start from `gtn_findings_26_2.yaml`) | Reader run to both projects | Guide or gxui agent; a person approves Galaxy issues |
| Task files and state checks | Field Guides to gxui | gxui agent, replacing `verify.py` minimums |
| `<step>.gxui.sh` with step IDs and routes | gxui to Field Guides | Release job |
| Verb with a UI test | gxui to Galaxy | Galaxy's normal review |

### Changes needed

- **gxui:** rebase on `release_26.2`; add verbs for workbook upload, the sample-sheet grid, notebook cells and the report editor; record routes in the transcript; let the loop harness use a local server, a guide and other agents. It is tied to Codex, test.galaxyproject.org and GTN pages.
- **Field Guides:** step IDs, exact on-screen labels, expected results as data, and the findings file.

If gxui stalls, suites A, B, C and E still work, and replays can use plain Playwright.

## 6. Phases

**Cost basis.** Recorded Codex browser runs took 13 minutes to 2 hours and 4.6 to 24 million input tokens, about 98% cached where that was measured. At Claude Opus 5.6 list prices (checked 2026-12-26) that is roughly **$2 to $8 a run**. It assumes another model would use similar tokens and caching, so treat it as a guess until phase 1. People's time and servers are extra.

| Phase | Work | Runs and model cost | Done when |
|---|---|---|---|
| **0. Checks and reviewers** | Workbook state checks, tested on right and wrong histories built through the API. Parser tests for sheet mistakes. Draft sections 2 to 4, then plant 10 faults, including omissions | 27 review calls (one clean and two faulty copies, 3 reviewers, 3 repeats); likely under $20 | Checkers reject every wrong history; each reviewer's catches and false alarms are known |
| **1. One literal guide** | Workbook guide on a local 26.2 server. Fix, rerun, write the first replay | 5 to 8 runs, $10 to $65 | A fresh run passes with no departures; a person has read a full transcript; the replay fails when a step is broken on purpose |
| **2. Comparisons** | Three conditions, five runs each, two tasks (one held-out). Repeat the guide condition with a second model family | 40 runs, $80 to $320 | We know whether the reader reports faults and whether the guide makes a difference |
| **3. People** | Five bench scientists on one guide; two raters | About 5 to 10 hours of sessions, plus recruiting and rating | Sticking points compared; each rubric criterion marked usable or advisory |
| **4. Upkeep** | Replay all three guides each release; two agent runs where something failed or changed | $4 to $16 per affected guide | A broken step opens an issue unprompted |

Phase 0 is useful even if nothing follows. The sample-sheet guide waits for its workflow.

**What small numbers can say.** Five passes out of five still allow a true failure rate up to 45% (95% bound); ten out of ten, 26%. Five passes against none is a clear difference (p = 0.008), but five against two is not (p = 0.17). Use these runs to find defects and large effects, compare skills on the same tasks in pairs [14], and don't publish precise success rates.

**Deferred on purpose:** a public leaderboard, a model grid, judge scores as a publishing gate, simulated novices, automatic transcript-to-test conversion, and evals of agent-assisted analyses.

## 7. Suggested changes to the design goals

- **Goal 4:** "an agent can check" should mean a script can check Galaxy's state. People or a calibrated judge check interpretation.
- **Goal 14:** add run IDs, the reader's model and its departures.
- **Goal 22:** checkers are themselves tested on known wrong results.
- **Goal 23:** split it. A *literal run* uses only the printed page and is required before publication. A *replay* is for upkeep and screenshots and doesn't replace it.
- **Goal 24:** rubric scores are advice until checked against human ratings.
- **Goal 25:** use separate dated statuses, such as "followed by an agent on 26.2", "replayed on 26.3" and "tested with 5 learners". Allow "agent reviewed" only for reviewers that pass the planted-error test.
- **Goal 26:** report agents and learners separately, and name the three conditions and a held-out set.
- **Goal 27:** replay every release; use agent runs only where something changed or failed.
- **Open question on "published":** a successful run should mean a literal run with no unresolved departures.

## 8. Risks and open questions

**Decisions for John**

1. Must a literal run pass before publication, with replays not counting? I recommend yes.
2. Can a page be published before a learner has tried it? I recommend yes, if its status says so.
3. Who recruits the five scientists, and do the sessions need institutional review?
4. Is about $100 for phases 0 and 1, then up to $320 for phase 2, acceptable? Can it include a second model provider?
5. Will gxui be proposed for Galaxy? Release replays shouldn't depend for long on a personal branch.
6. Should failed runs be published too? Goal 26 implies yes.

**To find out by trying**

- Will the reader report faults first, or work around them? If it doesn't report planted faults, fix the harness before trusting any pass.
- Can agents do these tasks without the guide? The 26.2 features are new, which may limit prior knowledge. The opposite problem exists too: in one benchmark, models dropped a correct belief for wrong supplied text over 60% of the time [15].
- How many departures come from the browser tool rather than the page?
- Does a local 26.2 server match usegalaxy.org for tools and wizard options?

**Risks**

- **Writing for the test.** Guides may become lists of checkable clicks. Teaching review and phase 3 are the counterweight.
- **Too much machinery for three guides.** Stop after phase 1 if literal runs find little that careful review didn't.
- **Moving target.** Fixes for the blank-row and numeric-name bugs will change the workbook guide's expected mistakes, so record the Galaxy commit with every result.

## 9. Sources

I read web sources through a summarizing tool, and mostly abstracts for the papers. Check figures before republishing them.

**Measured by companies**

1. GitBook Research (docs vendor), [docs defect experiment](https://www.gitbook.com/research/docs-defect-experiment), Oct 2026; 84 runs, one fictional API.
2. Microsoft for Developers, [Do inconsistent docs hurt AI coding agents?](https://developer.microsoft.com/blog/do-inconsistent-docs-hurt-ai-coding-agents/), Nov 2026; about 140 runs.

**Measured in research papers, some of them preprints**

3. Litvak, [100 planted errors](https://arxiv.org/abs/2611.12820), Nov 2026; false positives not measured.
4. Zubeldia et al., [Auditing AI peer reviewers](https://arxiv.org/abs/2611.17052), Nov 2026.
5. Zheng et al., [LLM-as-a-Judge](https://arxiv.org/abs/2306.05685), 2023; old models.
6. Panickssery et al., [LLM evaluators favor their own generations](https://arxiv.org/abs/2404.13076), Apr 2024.
7. Lee et al., [Reporting LLM-as-a-judge evaluations](https://arxiv.org/abs/2511.21140), ICML 2026; a method.
8. [SkillsBench](https://arxiv.org/abs/2602.12670), v4 Jun 2026.
9. Gloaguen et al., [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988), v3 Sep 2026.
10. Li et al., [Can LLMs estimate student struggles?](https://arxiv.org/abs/2512.18880), v2 May 2026.
11. Acquaye et al., [Take Out Your Calculators](https://arxiv.org/abs/2601.09953), v2 Apr 2026.
12. [OSWorld 2.0](https://arxiv.org/abs/2606.29537), v2 Jul 2026; human difficulty is estimated time.
13. Faulkner 2003, [as summarized by Human Factors International](https://www.humanfactors.com/newsletters/enough_is_enough.html); paper not opened.
14. Miller, [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640), Nov 2024; a method.
15. Wu et al., [ClashEval](https://arxiv.org/abs/2404.10198), v3 Feb 2025.

**Opinion:** Anthropic, [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents), Jan 2026, on grading outcomes over paths and reading transcripts.

**Prices:** [Claude pricing](https://platform.claude.com/docs/en/about-claude/pricing).

**Galaxy:** `test/evals/` on local `origin/dev` (2026-12-23); `release_26.2` at `fe84c387a65`; PRs [#22692](https://github.com/galaxyproject/galaxy/pull/22692) and [#23904](https://github.com/galaxyproject/galaxy/pull/23904); Foundry at `9f83fd55`; gxui at `cdbfecd0b71`; the [gxui pitch](../playwright/GALAXY_UI_DRIVER_PITCH.md) and its run ledger; [Galaxy news](https://galaxyproject.org/news/2026-06-09-llm-agents-reanalyze-rnaseq/); [GCC 2026 schedule](https://galaxyproject.org/events/gcc2026/schedule/).
