# Galaxy Field Guides status

Updated 2026-12-27. This is the running summary: what has been done, how the implementation works, what each tutorial covers, and the questions where an answer from John would help most. The project is at [jmchilton/galaxy-field-guides](https://github.com/jmchilton/galaxy-field-guides).

## What has been done

**The workbook guide is finished as far as agents can take it, and the other two are close behind.** For the workbook guide, a new agent that saw only the page completed every step and the final exercise in about 23 minutes, the saved Galaxy state passed all 35 checks, and all four reviews approve the current text. The notebook guide passed two repeats in a row and all four reviews. Its first independent reader then got everything right in 37 minutes (79 of 79 checks), but had to guess in three places. Those are reworded and approved again, and it needs one more repeat and a new reader. The RNA-seq guide now passes from start to finish in Galaxy, twice in a row with 34 of 34 checks, after testing showed that one step was wrong. All four reviewers are reading that version. Codex reviewed both [the approach](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/reviews/2026-12-26-codex-approach.md) and [the first tutorial](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/reviews/2026-12-26-codex-workbook-tutorial.md), and what it found is fixed. Nothing has been published.

## Implementation

- **Site.** Astro, Tailwind 4 and Vue 3, with galaxy-hub's colors and conventions. Guides are plain Markdown files. One plugin turns ordinary lists and quotations into numbered steps, tick boxes and colored boxes, so the same file also reads correctly in the hub, on GitHub and in Quarto. This replaces the Vue or MDX components that goal 9 expected.
- **Records.** Each guide has files that list its steps, what it depends on, and how it was made. `pnpm validate` checks them against the page.
- **Evidence.** Each run that counts keeps a copy of what Galaxy held at the end. A script grades that copy, and the tests grade it again.
- **Statuses.** Nobody types a status. The site works it out from the recorded runs and reviews, and each of those counts only for the version of the page it covered. Failed runs are shown too.
- **Publishing.** A guide needs a named person's approval, a run by an agent that followed only the page, and approved science and Galaxy reviews.
- **Conversion.** Sample guides convert to OTTR and build inside the real galaxy-hub. The hub doesn't copy downloads such as spreadsheets. All three guides now build there together, which GitHub checks on every push.
- **Server.** Scripts start a local Galaxy 26.2, install pinned tools and create a fresh account for each run.
- **Copying.** Every box with text to copy has a **Copy** button that works with the keyboard and keeps tabs.
- **Not finished.** Nothing repeats the guides on a schedule, and no reviewer has been tested on planted mistakes.

## Tutorials

- **`workbook-import`** — [page](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/workbook-import/index.md), waiting for a maintainer. The reader imports seven small phage libraries from a spreadsheet, checks them all at once, and finds that one of them looks like two phages. The archive record confirms it. The guide warns about mistakes that Galaxy doesn't report, and each was tried on the server first. Nobody has followed it on usegalaxy.org yet.
- **`notebook-to-workflow`** — [draft](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/notebook-to-workflow/index.md), text approved by all four reviews. The reader finds which genes change in one kind of mouse mammary cell, writes it up in a Galaxy Notebook, turns that into a workflow and runs it on a second kind of cell. The new report repeats the old typed sentences under new tables, and the reader learns to notice and correct that. The independent reader did notice. Still to come: a repeat on the final text and a second independent reader.
- **`sample-sheet-rnaseq`** — [draft](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/sample-sheet-rnaseq/index.md), in review. The reader describes four yeast samples in a sample sheet and finds the genes that change when CHD1 is missing. The guide's point is to check the samples before the genes: swapped labels give an empty list that looks like a result, and one file used twice gives a believable wrong list, both without a message from Galaxy. Still to come: the edits from the reviews, a repeat with the keyboard only, an automatic test of the workflow, and an independent reader.

## Found in Galaxy along the way

All 15 are in the project's [list of findings](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md). These seem most worth reporting, and none of them has been:

- **A workflow with several inputs starts with the same dataset in each, marked with green ticks.** The run finishes without a warning, and the heatmap looks plausible but shows the wrong numbers.
- **Files from a computer can be paired wrongly without a warning**, and the finished collection doesn't show it.
- **A keyboard route in the workflow editor removes a connection.** Enter on **Connect output** cuts the line to the next tool, and Escape doesn't bring it back.
- **In the sample sheet form, Tab after the last column jumps to the next sample's name**, and typing on overwrites it. A table pasted without a header row loses its first sample without a message.
- **Keyboard users can't leave a text cell in the notebook editor**, and can't choose the import type in the rule builder.
- **The History Graph is empty** for tools run by hand on our server. The three big public servers have the same setting, so it's probably empty there too.

The upload icon beside "Rule Based Data Import" does nothing in 26.2. Galaxy PR [#24113](https://github.com/galaxyproject/galaxy/pull/24113) fixed this on `dev`, and a backport is being prepared separately.

## Open questions

Ranked by how much an answer would help. Work continues on the default in each case.

1. **Who will be the named maintainer of the first guide?** Goal 2 requires a person who approves the page and answers for it. The workbook guide now waits only for this and the next question. Default: every guide stays a draft with no name on it.
2. **Where will the site live, and on which domain?** Feed entries use the domain in permanent IDs, so it has to be chosen before the first guide is published. Default: no site is deployed, and publishing is blocked.
3. **Is plain Markdown with one plugin acceptable instead of components (goal 9)?** Changing later means rewriting guides. Codex also recommends plain Markdown. Default: plain Markdown.
4. **Should the workbook guide wait for the open Galaxy fixes?** It now works around the bugs in 26.2 and warns about them. Default: it describes 26.2 as it is, and is updated when the fixes are released.
5. **Who can read the workbook guide as an expert, and which bench scientists could try it?** Codex suggests watching a few learners before claiming that the guides teach well. Default: a guide can be published without either, and its page says so.
6. **How does a person prove that an approval is theirs?** Today it's a line in a file. Recommended: a protected `main` branch, a required GitHub review of the approval file, and an agent account that can't approve. Default: unchanged until a guide is ready to publish.
7. **Who will upload the Zenodo deposit for the workbook guide?** It holds only small spreadsheets and a README. Default: the site serves the files, and the deposit is prepared but not uploaded.
8. **Is a full re-review for every page change acceptable?** Even a typo needs new reviews and a new approval, but not a new run. Default: yes, until it slows real work.
9. **Should the guides be repeated on a schedule?** That needs a machine that's always on and somebody who looks at failures. Default: not yet.
10. **Can somebody with an account on usegalaxy.org follow the workbook guide there?** All runs so far were on our own server. Default: the page says so.
