# Samples without a group end up together in a group called None

Finding 29 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2.rc1. Run evidence: [`runs/workbook-import/2026-12-27-explore-8/findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/2026-12-27-explore-8/findings.md).

- A workbook with `Outer List Identifier`, `Inner List Identifier`, `URI` and `File type` had the group in merged cells, each over two samples. It was imported through Rule-based Data Import.
- In the table before the import, the group cell of the second sample of each group was empty. There was no message.
- The collection turned green. It had a third group called `None`, with the second samples of both groups.
- A sheet with the group only in the first row of its samples gives the same table. That one wasn't imported.

The finding suggests stopping before the import when a list identifier is empty, as for a missing collection name.
