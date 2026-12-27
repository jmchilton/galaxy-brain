# Galaxy Field Guides status

Updated 2026-12-27. This is the running summary: what has been done, how the implementation works, what each tutorial covers, and the questions where an answer from John would help most. The project is at [jmchilton/galaxy-field-guides](https://github.com/jmchilton/galaxy-field-guides).

## What has been done

**One guide is finished as far as agents can take it, and the other two each need one more independent reader.** An independent reader is a new agent that sees only the page. The notebook guide has a reader's run that counts and four matching reviews, and now waits for people. The readers of the other two guides got every check right, but each run was ruled out for one thing the page left open: how big a difference counts, or a number that nobody can work out from the page. We hold to that rule strictly, and a reviewer decides, not the agent that ran the test. To stop finding such sentences one reader at a time, every question in the guides is now tested first: can a reader answer it from the page and the screen alone? The three guides also say what to do when a download from Zenodo fails. Codex reviewed both [the approach](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/reviews/2026-12-26-codex-approach.md) and [the first tutorial](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/reviews/2026-12-26-codex-workbook-tutorial.md), and what it found is fixed. Nothing has been published.

## Implementation

- **Site.** Astro, Tailwind 4 and Vue 3, with galaxy-hub's colors and conventions. Guides are plain Markdown files. One plugin turns ordinary lists and quotations into numbered steps, tick boxes and colored boxes, so the same file also reads correctly in the hub, on GitHub and in Quarto. This replaces the Vue or MDX components that goal 9 expected.
- **Records.** Each guide has files that list its steps, what it depends on, and how it was made. `pnpm validate` checks them against the page.
- **Evidence.** Each run that counts keeps a copy of what Galaxy held at the end. A script grades that copy, and the tests grade it again.
- **Statuses.** Nobody types a status. The site works it out from the recorded runs and reviews, and each of those counts only for the version of the page it covered. Failed runs are shown too, and older runs and reviews are folded away with a count.
- **Publishing.** A guide needs a named person's approval, a run by an agent that followed only the page, and approved science and Galaxy reviews.
- **Conversion.** Guides convert to OTTR, and the check now also catches lost tabs in text that readers copy. Guides also build inside the real galaxy-hub. The hub doesn't copy downloads such as spreadsheets. All three guides now build there together, which GitHub checks on every push.
- **Server.** Scripts start a local Galaxy 26.2, install pinned tools and create a fresh account for each run.
- **Copying.** Every box with text to copy has a **Copy** button that works with the keyboard and keeps tabs.
- **Testing the reviewers.** Two reviewers of the workbook guide each got a copy with six planted mistakes. The science reviewer found all six and the Galaxy reviewer four, without false alarms. The teaching and accessibility reviewers haven't been tested, and three teaching reviews of the notebook guide missed a printed answer that the independent reader found.
- **Accessibility.** An agent reviewed all three guides and approved them, and automatic checks pass. The whole RNA-seq guide can be done with the keyboard alone. Each later change to a page needs a short confirmation.
- **Not finished.** Nothing repeats the guides on a schedule. Nobody has tried a real screen reader, Firefox or Safari.

## Tutorials

- **`workbook-import`** — [page](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/workbook-import/index.md), 20 steps. Its fourth reader finished in 23 minutes with all 35 checks right, but was unsure how big a difference counts, so the run was ruled out. The text is being corrected. Still to come: a repeat, a new independent reader, and short confirmations from the reviewers. The reader imports seven small phage libraries from a spreadsheet, checks them all at once, and finds that one of them looks like two phages. The archive record confirms it. The guide warns about mistakes that Galaxy doesn't report, and each was tried on the server first. Nobody has followed it on usegalaxy.org yet.
- **`notebook-to-workflow`** — [draft](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/notebook-to-workflow/index.md), 30 steps. The reader finds which genes change in one kind of mouse mammary cell, writes it up in a Galaxy Notebook, turns that into a workflow and runs it on a second kind of cell. The new report repeats the old typed sentences under new tables, and the reader learns to notice and correct that. The current text passes all 79 checks, with and without failed downloads. The fifth independent reader followed the whole page without a guess, and all four reviewers approve it. It waits only for people: a named maintainer, an approval and the site's domain.
- **`sample-sheet-rnaseq`** — [draft](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/sample-sheet-rnaseq/index.md), 18 steps. The reader describes four yeast samples in a sample sheet and finds the genes that change when CHD1 is missing. The guide's point is to check the samples before the genes: swapped labels give an empty list that looks like a result, and one file used twice gives a believable wrong list, both without a message from Galaxy. Its second reader followed the whole page without a guess, and all four reviewers approved that text. Later rounds added the advice on failed downloads and a harder final task, where the reader finds a colleague's mistake, says what still has to be asked, and chooses the reference level. Readers three, four and five each got all 34 checks right, and each found one or two places where the page left them unsure. The latest is being corrected. Still to come: a repeat, a sixth independent reader, and short confirmations.

## Found in Galaxy along the way

All 25 are in the project's [list of findings](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md). These seem most worth reporting, and none of them has been:

- **A workflow with several inputs starts with the same dataset in each, marked with green ticks.** The run finishes without a warning, and the heatmap looks plausible but shows the wrong numbers.
- **Files from a computer can be paired wrongly without a warning**, and the finished collection doesn't show it.
- **The sample sheet form says "successfully created!" when a download failed.** The sheet in the history is red and empty, and the form still holds it.
- **A failed download changes a workflow input's name even after it's deleted.** When a workflow is made from the history, the good file's input gets "(2)" at the end of its name.
- **An empty cell in an optional number column stops the import of a pasted sample sheet** with "Unknown error".
- **A keyboard route in the workflow editor removes a connection.** Enter on **Connect output** cuts the line to the next tool, and Escape doesn't bring it back.
- **In the sample sheet form, Tab after the last column jumps to the next sample's name**, and typing on overwrites it. A table pasted without a header row loses its first sample without a message.
- **Most mistakes in an import workbook end in "An internal server error occurred".** We tried 12 faulty sheets, and 10 gave only that message. PR [#25540](https://github.com/galaxyproject/galaxy/pull/25540) covers the ones caused by a number or a date. Paired links without a list identifier, and more than two list identifiers, have no fix yet.
- **The sample sheet form ignores the rules a workflow sets for a column.** The server then rejects the sheet with "Unknown error", and what was typed in the table is lost.
- **Keyboard users can't leave a text cell in the notebook editor**, and can't choose the import type in the rule builder.
- **The History Graph is empty** for tools run by hand on our server. The three big public servers have the same setting, so it's probably empty there too.

The upload icon beside "Rule Based Data Import" does nothing in 26.2. Galaxy PR [#24113](https://github.com/galaxyproject/galaxy/pull/24113) fixed this on `dev`, and a backport is being prepared separately.

## Open questions

Ranked by how much an answer would help. Work continues on the default in each case.

1. **Who will be the named maintainer of the first guide?** Goal 2 requires a person who approves the page and answers for it. The notebook guide now waits only for this and the next question, and the other two will soon. Default: every guide stays a draft with no name on it.
2. **Where will the site live, and on which domain?** Feed entries use the domain in permanent IDs, so it has to be chosen before the first guide is published. Default: no site is deployed, and publishing is blocked.
3. **Is plain Markdown with one plugin acceptable instead of components (goal 9)?** Changing later means rewriting guides. Codex also recommends plain Markdown. Default: plain Markdown.
4. **Should the workbook guide wait for the open Galaxy fixes?** It now works around the bugs in 26.2 and warns about them. Default: it describes 26.2 as it is, and is updated when the fixes are released.
5. **Who can read the workbook guide as an expert, and which bench scientists could try it?** Codex suggests watching a few learners before claiming that the guides teach well. Default: a guide can be published without either, and its page says so.
6. **How does a person prove that an approval is theirs?** Today it's a line in a file. Recommended: a protected `main` branch, a required GitHub review of the approval file, and an agent account that can't approve. Default: unchanged until a guide is ready to publish.
7. **Who will upload the Zenodo deposit for the workbook guide?** It holds only small spreadsheets and a README. Default: the site serves the files, and the deposit is prepared but not uploaded.
8. **Is a full re-review for every page change acceptable?** Even a typo needs new reviews and a new approval, but not a new run. Default: yes, until it slows real work.
9. **Should the guides be repeated on a schedule?** That needs a machine that's always on and somebody who looks at failures. Default: not yet.
10. **Can somebody with an account on usegalaxy.org follow the workbook guide there?** All runs so far were on our own server. Default: the page says so.
