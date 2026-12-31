# Galaxy Field Guides status

Updated 2026-12-31. This summary covers progress, the implementation, the tutorials and the open questions. The [preview](https://jmchilton.github.io/galaxy-field-guides/) lists the current field-guide drafts. The project is at [jmchilton/galaxy-field-guides](https://github.com/jmchilton/galaxy-field-guides).

## Orbit paper pathway proposal

The [pathway tracker](https://github.com/jmchilton/galaxy-field-guides/issues/12) links seven proposals from [Verifiable Agentic Science on Public Infrastructure](https://www.biorxiv.org/content/10.64898/2026.10.26.761864v1). Each issue contains a Galaxy walkthrough, a separate Orbit companion, a fixture and expected results, and the remaining reader and platform checks. The sequence starts with interval overlap, then branches into quantification and time-course design, annotation and spatial uncertainty, and structure and clock comparisons.

The spatial pilot verified the maintained TISSUE wrapper at two alpha values in local Galaxy. Authenticated Orbit produced the same output tables as direct Galaxy at alpha 0.23. The [interval guide](https://github.com/jmchilton/galaxy-field-guides/issues/13) verified that swapped thresholds can preserve the row count while changing a pair. The [findings log](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md#45-bedtools-either-side-overlap-can-include-a-pair-that-touches-at-one-end) records a separate zero-base overlap when the B threshold is left blank. The tracker and child issues hold run scope and public-reader gates.

## Model tuning pathway

The five-stop draft pathway begins with optional GTN machine-learning basics and then presents DNA, protein and single-cell branches. The GTN stop links to the tested local Orbit adaptation, whose complete run passed 24 answer and 22 Galaxy checks. The RNA-seq sample-sheet and notebook guides used in the first mixed preview were removed from this pathway. [Model-tuning pathway](https://jmchilton.github.io/galaxy-field-guides/pathways/model-tuning/) · [GTN Orbit adaptation](https://jmchilton.github.io/galaxy-field-guides/orbit/gtn/statistics/machinelearning/)

The DNA branch begins with Evo2 fine-tuning and checkpoint restoration. In the isolated Brev development Galaxy, four corrected jobs completed with two training steps and micro-batch size one. A separate probe restored the model state from an independently hashed trained archive. Planemo passed. Both guarded browser replays stopped before submission, so the clean replay and literal reader run remain open. The Evo2 Orbit draft regraded to 34 answer and 16 Galaxy checks against the same saved state. [Evo2 draft](https://jmchilton.github.io/galaxy-field-guides/guides/evo2-finetuning/) · [Evo2 Orbit](https://jmchilton.github.io/galaxy-field-guides/guides/evo2-finetuning/orbit/)

Three new draft tutorials use reports that readers can download and interpret without a Galaxy account. Each has an Orbit companion.

- **BRCA1 scoring.** Match checkpoint roles and reference–alternate rows, calculate AUROC on fabricated examples, then read the report from one real Galaxy API run. The fixed 84-variant pilot gave 0.7761 starting and 0.7681 tuned. Its aggregate-only Orbit rehearsal passed 31 of 32 initially and 32 of 32 after an independently reviewed wording-only regrade. Live reader Galaxy execution remains unverified. [BRCA1 draft](https://jmchilton.github.io/galaxy-field-guides/guides/brca1-evo2-scoring/)
- **ESM-2 ranking.** Calculate a masked-token score and compare the fixed avGFP report against BLOSUM62. On the same 215 measured variants, Spearman ρ was −0.0035 for ESM-2 and 0.2366 for BLOSUM62. The report came from standalone inference. A Galaxy workflow and live Orbit run remain unverified. [ESM-2 draft](https://jmchilton.github.io/galaxy-field-guides/guides/esm2-avgfp-scoring/)
- **Geneformer baseline.** Design whole-donor folds and reproduce results from the saved AIDA confusion matrix. The local CPU baseline gave 0.7580 accuracy and 0.5542 macro F1. The Geneformer encoder comparison awaits pinned vocabulary and medians, and the Orbit conversation has no live run record. [Single-cell draft](https://jmchilton.github.io/galaxy-field-guides/guides/geneformer-cell-type-baseline/)

The full local suite, real preview link checker and four focused browser tests passed. The public preview includes the print correction for the BRCA1 practice tables. [Final CI and Pages run](https://github.com/jmchilton/galaxy-field-guides/actions/runs/52653391592)

Both project GPUs were independently confirmed stopped at 23:26 UTC on 2026-12-29. This pathway correction used no GPU. The prior compute estimate remains $13.13, with a $93.06 forecast including disk and reserves against the $500 cap. Actual billing and credits are unavailable. Participant deployment, a maintainer, and BRCA1 workbook redistribution remain open. [Project board](https://github.com/jmchilton/galaxy-field-guides/blob/main/planning/model-tuning/BOARD.md) · [Cost ledger](https://github.com/jmchilton/galaxy-field-guides/blob/main/planning/model-tuning/BREV.md)

## What has been done

**The original three guides are ready for a person to approve. The three new RNA-seq guides have passed local pilots and are first drafts.** The preview updates with every push that passes the checks. For each of the original three guides, an independent reader (a new agent that sees only the page) has followed the current steps and the final task without a guess, and every check was right. A reviewer decides whether such a run counts, not the agent that ran the test. The advice on using your own data took longest: reviewers who had never seen the guides found gaps there in all three, some of which could give a reader a wrong result without a message. These sections have been rewritten from tests in Galaxy with altered files, and a reading with fresh eyes is now a rule before a guide is published. The final text of each guide has been approved by all four kinds of review: teaching, science, Galaxy and accessibility. All of these reviewers are agents, and no person has tried a guide yet. The three guides also say what to do when a download from Zenodo fails. Codex reviewed both [the approach](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/reviews/2026-12-26-codex-approach.md) and [the first tutorial](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/reviews/2026-12-26-codex-workbook-tutorial.md), and what it found is fixed. No guide has been published as finished.

## Implementation

- **Site.** Astro, Tailwind 4 and Vue 3, with galaxy-hub's colors and conventions. Guides are plain Markdown files. One plugin turns ordinary lists and quotations into numbered steps, tick boxes and colored boxes, so the same file also reads correctly in the hub, on GitHub and in Quarto. Goal 9 first expected Vue or MDX components, and John approved its new wording on 2026-12-30.
- **Index and preview.** The home page has a card for each guide, and there are lists by topic, tag and pathway. GitHub Pages serves the site. Drafts are labeled, ask search engines not to list them, and stay out of the feeds and the catalog. The address is one setting, so the site can move to its own domain or into the hub.
- **Records.** Each guide has files that list its steps, what it depends on, and how it was made. `pnpm validate` checks them against the page.
- **What each step runs.** All 18 steps that start a tool or workflow now record it in `steps.yml`, with its inputs and the settings that matter, so Orbit or another program doesn't have to read the page. This was the suggestion from Dannon's agent. A script compares each record with the page and with a saved Galaxy run. For the three new RNA-seq guides that is their exploratory run. The reviews of the first three guides still count. The records are public in each guide's `record.json`. Imports aren't recorded, and Orbit doesn't use the records yet.
- **Evidence.** Each run that counts keeps a copy of what Galaxy held at the end. A script grades that copy, and the tests grade it again.
- **Statuses.** Nobody types a status. The site works it out from the recorded runs and reviews, and each of those counts only for the version of the page it covered. Failed runs are shown too, and older runs and reviews are folded away with a count.
- **Publishing.** A guide needs a named person's approval, a run by an agent that followed only the page, and approved science and Galaxy reviews.
- **Conversion.** Guides convert to OTTR, and the check now also catches lost tabs in text that readers copy. Guides also build inside the real galaxy-hub. The hub doesn't copy downloads such as spreadsheets. GitHub checks the combined build on each push.
- **Server.** Scripts start a local Galaxy 26.2, install pinned tools and create a fresh account for each run.
- **Copying.** Every box with text to copy has a **Copy** button that works with the keyboard and keeps tabs.
- **Testing the reviewers.** Each kind of reviewer got a copy of a guide with planted mistakes. In the workbook guide, the science reviewer found six of six and the Galaxy reviewer four of six. In the notebook guide, the teaching reviewer found four of five and the accessibility reviewer five of five. There were no false alarms. Three of the thirteen mistakes planted in the notebook guide weren't counted, and the [record](https://github.com/jmchilton/galaxy-field-guides/blob/main/evals/notebook-to-workflow/reviewers.md) says why.
- **Accessibility.** The review process calls for a new check when a page changes. Automatic checks run before each deployment. The steps of the CHD1 RNA-seq guide can be done with the keyboard alone. Using your own tables there can need a mouse, because three of Galaxy's cards react only to one, and the page says so before the reader changes anything. The box "Before you start" now tells people who use a screen reader how Galaxy says that an item is done or has failed. Each later change to a page needs a short confirmation.
- **Not finished.** Nothing repeats the guides on a schedule. Nobody has tried a real screen reader, Firefox or Safari.

## Tutorials

- **`workbook-import`** — [preview](https://jmchilton.github.io/galaxy-field-guides/guides/workbook-import/), 20 steps. The reader imports seven small phage libraries from a spreadsheet, checks them all at once, and finds that one of them looks like two phages. The archive record confirms it. The fifth independent reader's run counts, with all 35 checks right. The advice on your own spreadsheet now covers merged group cells, two spellings of a group, empty headers, and column names that Galaxy takes for its own, such as Genotype or a checksum. All four reviewers approve the final text, and so does a teaching reviewer who had no part in writing it. The guide now waits only for a maintainer, their approval and the feed ID (questions 3 and 4). Nobody has followed the guide on usegalaxy.org yet.
- **`notebook-to-workflow`** — [preview](https://jmchilton.github.io/galaxy-field-guides/guides/notebook-to-workflow/), 30 steps. The reader finds which genes change in one kind of mouse mammary cell, writes it up in a Galaxy Notebook, turns that into a workflow and runs it on a second kind of cell. The new report repeats the old typed sentences under new tables, and the reader learns to notice and correct that. The steps pass all 79 checks, with and without failed downloads, and the fifth independent reader's run counts. The page now lists every setting that must change when a reader's table has more or fewer columns. That list was tested in Galaxy with tables of seven and ten columns. The page also says which kinds of file work, and warns about numbers with decimal commas, which can give a heatmap with wrong colors without a message. All four reviewers approve the final text. The advice on saving such numbers from Excel hasn't been tried in Excel (question 13).
- **`sample-sheet-rnaseq`** — [preview](https://jmchilton.github.io/galaxy-field-guides/guides/sample-sheet-rnaseq/), 18 steps. The reader describes four yeast samples in a sample sheet and finds the genes that change when CHD1 is missing. The guide's point is to check the samples before the genes: swapped labels give an empty list that looks like a result, and one file used twice gives a believable wrong list, both without a message from Galaxy. In the final task the reader finds a colleague's mistake, says what still has to be asked, and chooses the reference level. The sixth independent reader's run counts, with all 34 checks right. The page also says which count tables fit. If their genes are in a different order, the list can have about 3,600 genes instead of 14, without a message. That advice has been tried in Galaxy, along with samples taken from the same patients before and after treatment. The page also gives a safe way to use one big CSV file: cutting columns straight out of it gave 709 genes instead of 14 in a test, and converting it in Galaxy first gave the right 14. All four reviewers approve the final text.

## Three new RNA-seq drafts

The [comparison of five datasets](https://github.com/jmchilton/galaxy-field-guides/blob/main/planning/rnaseq-options.md) led to three guides. Each ran in the browser on an isolated Galaxy 26.2.rc1. Times below include the local queue after upload.

| Draft | What the pilot showed | Workflow time |
| --- | --- | --- |
| [Fly heads and copper](https://jmchilton.github.io/galaxy-field-guides/guides/fly-copper-rnaseq/) | BRC identified eight pairs. The pilot lacked Aspera, so the guide uses verified ENA downloads. MtnA increased in all four strains. | 20 min |
| [Yeast under low oxygen](https://jmchilton.github.io/galaxy-field-guides/guides/yeast-oxygen-rnaseq/) | Six cultures illustrate the gap between mapping and assignment. ANB1 and HEM13 agreed in direction with the original study. | 9 min |
| [Airway cells](https://jmchilton.github.io/galaxy-field-guides/guides/airway-paired-rnaseq/) | Matching the four cell lines reduced the CRISPLD2 standard error from 0.261 to 0.180. These are the Focaloop E08 samples with Bioconductor counts. | 4 min per model |

**Start with fly for a second guide.** It extends CHD1 to paired reads and a second organism. Fly and yeast pin [IWC #1584](https://github.com/galaxyproject/iwc/pull/1584) with rnaseq-pe v1.8. Airway reuses CHD1’s count workflow from before [IWC #1583](https://github.com/galaxyproject/iwc/pull/1583) merged. All five Planemo cases passed, alongside 173 checks on saved Galaxy histories. All three converted to OTTR. Next come scripted replays, independent reviews, literal runs and human approval. Public server execution and a complete keyboard route remain unverified.

## The guides in Orbit

[Orbit](https://galaxyproject.org/agents/orbit/) is Galaxy's own agent. The aim is that a learner can do each guide's analysis by talking to it, with the same results and the same things learned. **All six guides have an Orbit page since 2026-12-29, as drafts on the preview.** A script played the learner in every run, so nobody has learned from a page yet. The table shows the newest saved run with the messages on each page.

| Page | Results in Galaxy | Orbit's answers | Minutes | Tokens, millions |
|---|---|---|---|---|
| [CHD1 yeast](https://jmchilton.github.io/galaxy-field-guides/guides/sample-sheet-rnaseq/orbit/) | 34 of 34 | 41 of 41 | 12 | 4.9 |
| [Phages](https://jmchilton.github.io/galaxy-field-guides/guides/workbook-import/orbit/) | 35 of 35 | 40 of 42 | 12 | 6.2 |
| [Notebook to workflow](https://jmchilton.github.io/galaxy-field-guides/guides/notebook-to-workflow/orbit/) | 79 of 79 | 51 of 52 | 21 | 14.8 |
| [Airway](https://jmchilton.github.io/galaxy-field-guides/guides/airway-paired-rnaseq/orbit/) | 52 of 52 | 59 of 59 | 17.5 | 5.0 |
| [Yeast oxygen](https://jmchilton.github.io/galaxy-field-guides/guides/yeast-oxygen-rnaseq/orbit/) | 66 of 66 | 69 of 69 | 29 | 9.1 |
| [Fly copper](https://jmchilton.github.io/galaxy-field-guides/guides/fly-copper-rnaseq/orbit/) | 55 of 55 | 68 of 68 | 33 | 8.1 |

- **Start here:** [Do a guide with Orbit](https://jmchilton.github.io/galaxy-field-guides/orbit/) explains the setup and lists the pages. The front page, the cards and the guides link to them. Nobody has tried a page on a public server or in Orbit's desktop app.
- **Agents now do this for every new guide.** It is step 11 in the repository's `AGENTS.md`, with its own skill, `orbit-page`. `pnpm orbit check` lists guides without a page. A missing page doesn't hold back a guide.
- **No phage run passed everything.** The newest one missed the table of imported files because of a mistake in our script. That is fixed, and the first three messages then passed. The whole run hasn't been repeated.
- **The one miss in the notebook run** is a check for a number that the message never asks for (question 2).
- **Large downloads from the European archive often break off.** Orbit imports each file by itself with its checksum and repeats the broken ones. For the fly guide, 8 of 16 files needed that in the saved run.
- **It half noticed swapped labels.** Orbit said that no gene is significant and that the CHD1 check didn't fit, but not that samples look swapped. This was one run.
- **It can miscopy.** It once wrote a wrong gene ID while retyping a right table.
- **It asks before each run**, and the learner compares the settings and approves. The guides on the web have no such moment.
- **Gaps in Orbit 0.9.1.** It can't propose a tool whose ID has a space, such as Select first, so the learner runs that one by hand. Its upload tool doesn't record the link of a file. Neither has been reported (question 1).
- **Cost.** One run takes 10 to 35 minutes and 4 to 17 million tokens by Orbit's count, most of them cached.

[How it works, and the transcripts](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/ORBIT.md).

## The guides on a phone

Marius proposes a layout of Galaxy for phones in [#25498](https://github.com/galaxyproject/galaxy/pull/25498). It isn't merged, so nobody can follow these pages yet. Both are drafts and say so.

- **Two guides have a page for phones:** [notebook to workflow](https://jmchilton.github.io/galaxy-field-guides/guides/notebook-to-workflow/phone/) and [CHD1 yeast](https://jmchilton.github.io/galaxy-field-guides/guides/sample-sheet-rnaseq/phone/). Our script followed each from start to end on an emulated phone, final task included, and passed all 79 and all 34 checks. Nobody has tried a real phone.
- **A page is the guide's own text with a short list of changes.** If somebody edits a sentence that a change belongs to, the tests fail, so the two can't drift apart. The replays and checks are the same as for a computer, with `--phone`.
- **They have a Galaxy of their own**, on another port and with its own database, built from the pull request. The shared server isn't touched.
- **Some steps need another way on a phone.** In a notebook, the list of datasets is cut off, so the reader types the name. An edited report is empty until the phone is turned sideways, and on a small phone it stays empty. In CHD1, the pasted sheet and its table have too little room.
- **Not tried on a phone:** the sections about the reader's own data, and most recoveries.
- **Two of the problems come from the pull request itself**, and we know the lines (question 14). They are in section 43 of the findings.

[How it works](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/PHONE.md).

## Videos

The Evo2 Galaxy and Orbit videos have reviewed scripts and 1080p review MP4s in the local `~/projects/gfg-evo2-video` worktree on `video-evo2`. The Galaxy cut (5:08) illustrates the corrected pilot. The Orbit cut (4:10) illustrates its saved review and distinguishes it from the historical staging-only example. Chickenstraws exported all eight chapters with one capped render worker. The joined video, WebVTT captions and chapter timings passed technical checks and sampled visual review. Listening and approval remain open. The current Galaxy replay stops before submission and uses a different interface from the video recorder, so the Galaxy cut uses illustrations.

**The first full video, of the CHD1 guide, is done. John likes it, and nothing is published.** It takes 8 and a half minutes, in five parts: the question, uploading, the sample sheet, the run with the check of the samples, and the list of genes. It shows real Galaxy with a computer's voice, captions, a pointer, zooms and small animations. It leaves out the final task, using your own data and most recoveries. It needs no account, key or graphics card: the guide's replay drives Galaxy, Kokoro speaks and HyperFrames renders.

- **The code and the script are on the local branch `video`** in `~/projects/gfg-video` on `chickenstraws`, not pushed. `docs/VIDEO.md` there explains the format. The scripts have no tests of their own. `pnpm test` passed on the branch before the changes to the recorder of 2026-12-30.
- **A changed sentence needs no new run in Galaxy**, because the film is made of pictures around each click and key. It takes a new line of speech and one part rendered again, a few minutes.
- **Time:** about 11 minutes to film on a busy machine, and 10 to render.
- **One mismatch on the screen:** the run took 6 minutes, and the finished page says "invoked 38 minutes ago". The end of the run and the report were filmed later, in the same history, after our recorder was stopped by mistake.
- **Only guides with a replay can be filmed.**
- **Three draft skills now describe the work:** `video-script`, `make-video` and `review-video`. The agents that used them for the second video logged what was missing or wrong, and most of it is now in the skills or the tools.
- **The second video, of the phage guide (`workbook-import`), is done and waits for John to watch it.** It takes 12 minutes. New agents wrote the script and made the video from the skills. John left the check of the script to the agent, which compared it with the guide and its records. No biologist has checked it.
- **A new agent reviewed the second video in single pictures** and found nothing that must be fixed. Its nine suggestions were followed as far as the film allows, and no new reviewer has seen the changed version.
- **Nobody has listened to the second video yet**, and agents can't.
- **The recorder now handles pages inside a frame**, and filmed a real MultiQC report. It blurs the paths of our server.
- **Before it is published** it needs a channel, a person who approves the guide and the video, and a line in the description that the voice is made by a computer.

## Found in Galaxy along the way

The project's [list of findings](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md) has more than 30. These seem most worth reporting, and none of them has been:

- **A file with the wrong checksum becomes an empty, green file in a collection.** Nothing says that the download was rejected.
- **The page of a workflow run counts failed jobs as complete.** With both heatmaps failed, it still said "24 of 24 jobs complete". The words never say that a job failed. The signs are a tab called **Debug** and a red end of the progress bar.
- **DESeq2 joins count tables without comparing their genes.** If the tables have column names and list the genes in a different order, the result is wrong and there is no message. In our test in Galaxy, 3,616 genes came out instead of 14, and every job was green.
- **heatmap2 draws wrong colors for numbers with a decimal comma**, without a message, because it replaces each number by its place in a sorted list.
- **Cut ignores quotation marks when it splits at commas.** A description such as "actin, beta" moves the counts into another column, without a message.
- **In a workbook, samples without a group end up together in a group called "None".** This happens with merged cells, and the collection is green.
- **A checksum column called SHA1 or SHA256 stops a workbook import.** The only message is "Cannot read properties of undefined (reading 'jobs')". We saw it with SHA256, and the server's code refuses SHA1 in the same way.
- **A workflow with several inputs starts with the same dataset in each, marked with green ticks.** The run finishes without a warning, and the heatmap looks plausible but shows the wrong numbers.
- **Files from a computer can be paired wrongly without a warning**, and the finished collection doesn't show it.
- **The sample sheet form says "successfully created!" when a download failed.** The sheet in the history is red and empty, and the form still holds it.
- **A failed download changes a workflow input's name even after it's deleted.** When a workflow is made from the history, the good file's input gets "(2)" at the end of its name.
- **Text typed into a new report can disappear.** Galaxy loads a new report twice, and a slow answer replaces what was typed, without a message. We made it happen on `dev`. The code in 26.2 is the same.
- **An empty cell in an optional number column stops the import of a pasted sample sheet** with "Unknown error".
- **A keyboard route in the workflow editor removes a connection.** Enter on **Connect output** cuts the line to the next tool, and Escape doesn't bring it back.
- **In the sample sheet form, Tab after the last column jumps to the next sample's name**, and typing on overwrites it. A table without a header row also goes wrong without a message: an uploaded one loses its first sample, and a pasted one loses its conditions and replicates.
- **Most mistakes in an import workbook end in "An internal server error occurred".** We tried 12 faulty sheets, and 10 gave only that message. PR [#25540](https://github.com/galaxyproject/galaxy/pull/25540) covers the ones caused by a number or a date. Paired links without a list identifier, and more than two list identifiers, have no fix yet.
- **The sample sheet form ignores the rules a workflow sets for a column.** The server then rejects the sheet with "Unknown error", and what was typed in the table is lost.
- **Keyboard users can't leave a text cell in the notebook editor**, and can't choose the import type in the rule builder.
- **The History Graph is empty** for tools run by hand on our server. The three big public servers have the same setting, so it's probably empty there too.

The upload icon beside "Rule Based Data Import" does nothing in 26.2. Galaxy PR [#24113](https://github.com/galaxyproject/galaxy/pull/24113) fixed this on `dev`, and a backport is being prepared separately.

## Open questions

Ranked by how much an answer would help. Work continues on the default in each case.

1. **Should we report the two gaps to the Orbit project, and can you try one of the Orbit pages?** The tool ID with a space looks like a one-line fix. Going through [the CHD1 yeast page](https://jmchilton.github.io/galaxy-field-guides/guides/sample-sheet-rnaseq/orbit/) with `pnpm orbit try sample-sheet-rnaseq` would show whether it teaches. Default: nothing is reported, and all six pages stay drafts.
2. **Should we remove the check for the *Hmgcr* P value in Orbit's notes from the notebook route, and grade the saved run again?** The message never asks Orbit to write that number down. The other way is to ask for it, which needs a new run of about 15 million tokens. Default: the page keeps showing 51 of 52.
3. **Who will be the named maintainer of the first guide?** Goal 2 requires a person who approves the page and answers for it. The original three guides are ready and wait only for this and the next question. The workbook guide is the best one to start with. Default: every guide stays a draft with no name on it.
4. **Is `jmchilton.net` with the date of the decision all right as the feeds' permanent ID?** Readers don't see it, and the site can move later, but the ID can't change once the first guide is published. Default: the preview stays at its GitHub address, and publishing is blocked.
5. **What should happen to the three guides that use saved results?** BRCA1, ESM-2 and Geneformer need no Galaxy, so they don't meet goal 4 as John approved it on 2026-12-30. None of the four model-tuning guides names its reader, which the new goal 40 asks of a guide that isn't for bench scientists. The choices are a third type of page with its own rubric, moving them out of this project, or waiting until their steps run in Galaxy. Default: they stay drafts as they are, and the pathway keeps its title.
6. **Should the workbook guide wait for the open Galaxy fixes?** It now works around the bugs in 26.2 and warns about them. Default: it describes 26.2 as it is, and is updated when the fixes are released.
7. **Who can read the workbook guide as an expert, and which bench scientists could try it?** Codex suggests watching a few learners before claiming that the guides teach well. Default: a guide can be published without either, and its page says so.
8. **How does a person prove that an approval is theirs?** Today it's a line in a file. Recommended: a protected `main` branch, a required GitHub review of the approval file, and an agent account that can't approve. Default: unchanged until a guide is ready to publish.
9. **Who will upload the Zenodo deposit for the workbook guide?** It holds only small spreadsheets and a README. Default: the site serves the files, and the deposit is prepared but not uploaded.
10. **Is a full re-review for every page change acceptable?** Even a typo needs new reviews and a new approval, but not a new run. It has begun to slow the work: correcting how one source was written in the notebook guide's records ended all four approvals. Recommended: when only the records change and the page's text doesn't, only the reviewer it concerns confirms it. Default: the strict rule stays.
11. **Should the guides be repeated on a schedule?** That needs a machine that's always on and somebody who looks at failures. Default: not yet.
12. **Can somebody with an account on usegalaxy.org follow the workbook guide there?** All runs so far were on our own server. Default: the page says so.
13. **Does somebody have an Excel that uses decimal commas, such as a German or French one?** The test takes five minutes: save a small sheet with numbers like 0,01 as tab-separated text, open it in a text editor, and see whether the numbers have quotation marks. If they do, the notebook guide needs one more sentence. Default: the advice stays as it is, and the records say that it wasn't tried in Excel.
14. **Should Marius hear about the two phone problems that his pull request causes?** They are the cut-off list of datasets and the empty edited reports. Both have a known cause. Default: nothing is posted, and they stay in our findings.
