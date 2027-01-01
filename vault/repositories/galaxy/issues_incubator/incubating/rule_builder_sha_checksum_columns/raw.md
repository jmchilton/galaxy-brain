# Checksum columns in imports

Finding 30 in the Galaxy field guides' [`docs/galaxy-findings.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md), seen in the browser on 26.2.rc1. Run evidence: [`runs/workbook-import/reviews/2026-12-27-galaxy-9.md`](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/workbook-import/reviews/2026-12-27-galaxy-9.md).

- A workbook with `List Identifier`, `URI`, `File type` and a `SHA256` column was uploaded through **Rule-based Data Import** > **Collections** > **External Workbook**.
- The table said "Set column D as Hash (SHA256)". **Import** ended in "Unknown error encountered: TypeError: Cannot read properties of undefined (reading 'jobs')". The server had answered 400: "Input should be 'MD5', 'SHA-1', 'SHA-256' or 'SHA-512'".
- SHA1 was refused by the same server code, outside the server. SHA512 was only read: the client looks for `hash_sha515`.

Two related claims were checked with it:

- **From finding 32:** a sheet with two links per row has only one checksum column, so it isn't clear or not possible to give each link its own. The rest of finding 32 is [its own record](../collection_bad_checksum_not_failed/index.md).
- **From the branch for finding 29:** SHA512 columns are ignored without a message (`hash_sha515`).

The [import failures branch](../../../branches/active/fetch_import_failures_26_2/index.md) had also noted, and left out, that the reverse file of a paired sample sheet gets the checksum of the forward file.
