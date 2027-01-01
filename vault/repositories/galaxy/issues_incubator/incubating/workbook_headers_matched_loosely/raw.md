# Workbook headers that are read as something else

Findings 3 and 26 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2.rc1. Run evidence: [`2026-12-27-explore-7`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/2026-12-27-explore-7/findings.md) for Urine and [`2026-12-27-explore-8`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/2026-12-27-explore-8/findings.md) for file types.

- **Finding 26:** a column `Urine` is taken for a link, because the header starts with "uri". A sheet with one link per sample becomes a sheet of pairs. Only uploaded as far as the table, not imported.
- **Finding 3:** a column `Sample type` or `Genotype` is taken for the file type, because the header ends in "type". **Import** ends in "Unknown error encountered: TypeError: Cannot read properties of undefined (reading 'jobs')". Two other mistakes give the same message: a file type that Galaxy doesn't know, and text in the place of a link.

Finding 26 suggests accepting only a number or the end of a word after "uri" and "url".
