# Galaxy Field Guides status

Updated 2026-12-26. This is the running summary: what has been done, how the implementation works, what each tutorial covers, and the questions where an answer from John would help most. The project is at [jmchilton/galaxy-field-guides](https://github.com/jmchilton/galaxy-field-guides).

## What has been done

The site, the checks, the converters and the skills are built. An independent review of the metadata and publishing rules found 14 problems, all valid. They are fixed, apart from two small points left for later. The workbook guide is a complete draft, written after the whole analysis was done on a Galaxy 26.2 server. Its author is still testing it with a replay script. No agent has followed the page independently yet, and its science, teaching and accessibility haven't been reviewed. The other two guides are outlines. Nothing has been published.

## Implementation

- **Site.** Astro, Tailwind 4 and Vue 3, with galaxy-hub's colors and conventions. Guides are plain Markdown files. One plugin turns ordinary lists and quotations into numbered steps, tick boxes and colored boxes, so the same file also reads correctly in the hub, on GitHub and in Quarto. This replaces the Vue or MDX components that goal 9 expected.
- **Records.** Each guide has files that list its steps, what it depends on, and how it was made. `pnpm validate` checks them against the page.
- **Statuses.** Nobody types a status. The site works it out from the recorded runs and reviews, and each of those counts only for the version of the page it covered.
- **Publishing.** A guide needs a named person's approval, a run by an agent that followed only the page, and approved science and Galaxy reviews.
- **Conversion.** Sample guides convert to OTTR and build inside the real galaxy-hub. The hub doesn't copy downloads such as spreadsheets.
- **Server.** Scripts start a local Galaxy 26.2, install pinned tools and create a fresh account for each run.
- **Not finished.** Guides that go stale aren't marked automatically, and no reviewer has been tested on planted mistakes.

## Tutorials

- **`workbook-import`** — [draft](https://github.com/jmchilton/galaxy-field-guides/blob/main/content/guides/workbook-import/index.md). The reader imports seven small phage libraries from a spreadsheet, checks them all at once, and finds that one of them looks like two phages. The archive record confirms it. The guide warns about mistakes that Galaxy doesn't report, and each was triggered on the server first.
- **`sample-sheet-rnaseq`** — outline only. New agents will build it from the project's own documentation, to test whether that documentation is good enough.
- **`notebook-to-workflow`** — outline only, same plan.

## Found in Galaxy along the way

- The upload icon beside "Rule Based Data Import" does nothing in 26.2. Galaxy PR [#24113](https://github.com/galaxyproject/galaxy/pull/24113) fixed this on `dev`, and a backport is being prepared separately.
- The rest are in the project's [list of findings](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md).

## Open questions

Ranked by how much an answer would help. Work continues on the default in each case.

1. **Who will be the named maintainer of the first guide?** Goal 2 requires a person who approves the page and answers for it. Default: every guide stays a draft with no name on it.
2. **Where will the site live, and on which domain?** Feed entries use the domain in permanent IDs, so it has to be chosen before the first guide is published. Default: no site is deployed, and publishing is blocked.
3. **Is plain Markdown with one plugin acceptable instead of components (goal 9)?** Changing later means rewriting guides. Default: plain Markdown.
4. **Who can read the workbook guide as an expert, and which bench scientists could try it?** Default: a guide can be published without either, and its page says so.
5. **Who will upload the Zenodo deposit for the workbook guide?** It holds only small spreadsheets and a README. Default: the site serves the files, and the deposit is prepared but not uploaded.
6. **Is a full re-review for every page change acceptable?** Even a typo needs new reviews and a new approval, but not a new run. Default: yes, until it slows real work.
