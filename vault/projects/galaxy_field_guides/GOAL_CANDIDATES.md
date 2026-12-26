# Candidate goals

Proposed 2026-12-26 for John to accept, change or reject. `DESIGN_GOALS.md` hasn't been changed.

They merge four pieces of work done separately: design reviews by [Codex](reviews/codex.md) and [Fable](reviews/fable.md), [research on agent-written manuals](RESEARCH_AGENT_WRITTEN_MANUALS.md), and the [evals plan](EVALS_PLAN.md).

**Shared conclusion:** the current goals describe the site well. They say much less about how we know a guide is true and that a scientist can follow it.

## Recommended new goals

31. **Run before writing.** An exploratory run on a real Galaxy server comes before a guide's outline is approved. Expected results in the outline link to that run or to another named source.
    - *Why:* goal 23 only requires a run before publication. All three outlines are waiting for review with results nobody has seen in Galaxy.
    - *From:* Fable.
32. **The printed page is enough.** Before publication, an agent follows the rendered page in a browser with a fresh account. It can't see the outline, Galaxy's source, the API or gxui. It records each place it had to guess or depart from the text, and any unresolved departure blocks publication, even if the final result is right.
    - *Why:* capable agents work around bad instructions. In one study they recovered in 130 of 133 runs that used an outdated path, and none corrected the instructions.
    - *From:* all four.
33. **Checks are shown to catch wrong answers.** Checkers and agent reviewers are tested on planted mistakes, such as swapped read pairs, swapped conditions, a reversed fold change or a missing step. A reviewer's status counts only if its catch rate is known. Values that support a biological conclusion have a source other than the run being checked.
    - *Why:* a check built from the first run's output will pass a wrong first run. In a trial of 607 BMJ reviewers, they found 2.58 of 9 planted major errors on average.
    - *From:* Codex, manuals research, evals plan.
34. **Scientific claims have evidence.** Each conclusion points to an output, a source or a stated assumption. Every guide says what the reader can and can't conclude. Someone who has read the cited paper and knows the field checks the claims, and the page says so if nobody has.
    - *Why:* a guide can run perfectly and still teach something wrong. The reviews found examples in our outlines, listed below.
    - *From:* Codex, manuals research.
35. **Readers know where it works.** Each guide lists the Galaxy version, tools and features it needs. A scheduled check compares that list with the public servers, and the page names the servers where it should work. At least one is open to ordinary accounts.
    - *Why:* on 2026-12-26 usegalaxy.org, .eu and .org.au had three different default DESeq2 versions, and .org.au lacked *Sample sheet to tabular*.
    - *From:* Codex, Fable, manuals research.
36. **Everything a guide depends on is pinned and owned.** Datasets, workflows, spreadsheets, tool versions, open pull requests and known bugs are listed in one file per guide, each with a version and an owner. A change to any of them prompts a recheck, and advice that works around a bug is removed once the fix ships.
    - *Why:* the RNA-seq guide depends on two open IWC pull requests and a workflow that doesn't exist yet.
    - *From:* Codex, Fable.
37. **Evidence expires.** A run or review applies to one version of the page and its dependencies, and changing either clears the affected status. The status is also written in the Markdown, feeds and converted copies, and names the most important missing check.
    - *Why:* otherwise a page keeps its "executed" badge after its workflow changes, and agents reading the Markdown never see the badge.
    - *From:* Codex, manuals research.
38. **Readers can use it on their own data.** Each guide says what to change, what the method assumes and when to stop. It ends with a short task that gives a goal and a way to check the answer, but no steps.
    - *Why:* someone can follow every click and still be unable to import their own spreadsheet. Across 24 studies, training that encouraged errors helped most on unfamiliar tasks (d = 0.80).
    - *From:* Codex, Fable, manuals research.
39. **Each step has one record.** Every hands-on step has a stable ID and one structured record of its expected result, labels and check. The page, checker, screenshots and replay script use that record or are checked against it.
    - *Why:* without this, four copies of each instruction drift apart. It shapes the content model, so it's expensive to add later. Keep the record beside the Markdown so goal 8 still holds.
    - *From:* Fable, evals plan.

**Smaller additions, each from one report:** limit how much review one maintainer is asked to do, and batch routine updates (Fable, similar in the manuals research); test whether agents can leave a correct page alone (manuals research); give every step a "this didn't work" link (Fable).

## Changes to existing goals

- **18 to 20, GTN FAQs: keep, but do later.** Link to FAQs at first. Both reviews suggest this. The license is unsettled, and the RNA-seq outline found three FAQs that don't match the 26.2 client. Goal 19 would stop us from correcting them in place.
- **23, execution: split it.** A literal run from the page (goal 32) is needed to publish. A scripted replay is for upkeep and screenshots, and never counts as a literal run.
- **26, evaluation: start smaller.** Track completion, departures, wrong results and cost. Leave public model benchmarks for later.
- **29, OTTR: keep, but build it after the first guide.** Convert one sample page early to find out what gets lost.
- **4, scope:** "an agent can check" should mean that a script can check Galaxy's state. People, or a judge tested against people, check interpretation.

## Prove this first

One slice of the workbook guide, sections 2 to 4, on a local 26.2 server: run it, write the page, have an agent follow only the page, and check the result by script. Fable and the evals plan both chose this guide. It also settles whether the second GC peak in library 6-LMG is visible in the plot, which the guide depends on.

Codex would start with a cut-down notebook guide. Its best idea fits as the second slice: leave a sentence about the first dataset in the report on purpose, and see whether review catches it.

## gxui

The loop is worth building, with one rule: **a gxui run never counts as a reader following the page.** Its import helper opens `/rules` directly, so it would pass even if the workbook guide's first instruction were wrong. The guides give gxui realistic tasks and exact answers. gxui gives the guides cheap replays, repeatable screenshots and early warning after a release. It can't yet upload a workbook from the command line, type in the sample sheet grid or use the notebook's cell editor.

## What was checked

Confirmed against source data, code or the original publication:

- **Notebook guide.** It asked which genes "change most" but ranks by P value. The luminal top 10 by P value and by size of change share only two genes. **Reworded.**
- **RNA-seq guide.** It said about 10% of the final gene list may be false alarms. The workflow filters by fold change afterwards, so that figure doesn't carry over to the final list. **Corrected.**
- **Notebook guide.** The second heatmap still shows all 12 samples from both cell types. **Now stated.**
- **Notebook guide.** GEO GSE60450 confirms the outline's key for all 12 samples. **Source added.**
- The public server versions, the gxui route, and the main figures quoted from the research.

Not accepted as written:

- Fable says the TEF4 check "will flip". The upstream test pins the value at 0.097, so it should repeat with fixed inputs and tool versions. It's still fragile, and the lesson shouldn't depend on that gene.
- Codex questions whether the fold-change cutoff is built into the P values. In both tables, every gene at or below the cutoff has t = 0 and none above it does, so the outline's reading is well supported.

Still open in the outlines:

- **Workbook:** its question promises more than GC content can show, and nobody has read the full paper.
- **RNA-seq:** the outline credits the counting method for TEF4 dropping out, but the DESeq2 version differs too.

No guide has been run in Galaxy, and no eval has been run.
