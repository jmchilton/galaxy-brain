# A file with the wrong checksum becomes an empty, green file in a collection

Finding 32 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2.rc1. Run evidence: [`runs/workbook-import/2026-12-27-explore-9/findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/2026-12-27-explore-9/findings.md).

- A workbook with `List Identifier`, `URI 1`, `URI 2`, `File type` and one `MD5` column, holding the forward file's checksum, was imported as `list:paired`.
- The collection turned green with no message. The reverse file was green too, with 0 bytes and the format `data`.
- On 2026-12-29 a paired sample sheet with one wrong `MD5`, sent to `POST /api/tools/fetch`, ended the same way. The same file as a single dataset turned red with "Failed to validate upload with [MD5]".

The finding's second question, what one checksum column should mean beside two links, isn't part of this issue. See the [debrief](debrief.md).

Not security-relevant: the content that failed the check is dropped, not kept.
