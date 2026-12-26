# Galaxy Field Guides status

Updated 2026-12-26. This is the running summary: what has been done, how the implementation works, what each tutorial covers, and the questions where an answer from John would help most.

## What has been done

Work on the implementation started on 2026-12-26. The project has its own Git repository, on chickenstraws only for now, holding the design goals, the evals plan, the three outlines and an agreed file layout. One agent is setting up a Galaxy 26.2 server and building the first guide on it. A second is building the Astro site, the validation and the skills. No guide has been run or written yet.

## Implementation

Not built yet. The repository is at `~/projects/repositories/galaxy-field-guides` and has no remote.

## Tutorials

- **`workbook-import`** — in progress. The reader imports seven small phage libraries from a spreadsheet, checks them all at once and finds the one that holds two phages.
- **`sample-sheet-rnaseq`** — outline only. It will be built from the project's own documentation, to test whether that documentation is good enough.
- **`notebook-to-workflow`** — outline only, same plan.

## Open questions

Ranked by how much an answer would help. Work continues on the default in each case.

1. **Where should the repository live, and can it be public?** Until it is on GitHub there are no page previews, no CI runs and no links to share. Default: it stays local.
2. **Who will be the named maintainer of the first guide?** Goal 2 requires a person who approves the page and answers for it. Default: every guide stays a draft with no name on it.
3. **Who will upload the new Zenodo deposit for the workbook guide?** It holds only small spreadsheets and a README. Default: the site serves the files, and the deposit is prepared but not uploaded.
4. **Can a guide be published before a bench scientist has tried it?** Default: yes, if its status says so.
