---
upstream_base_branch: release_26.2
related_records: galaxy/issues_incubator/fetch_failed_download_reported_as_success
---
# Import forms report downloads that failed

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:fetch_import_failures_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2)
- [Prepared issue](../../../issues_incubator/incubating/fetch_failed_download_reported_as_success/index.md) (not filed)

## Status

- **Branch:** READY, head `188ff10e03a`, 14 commits. Hardened three times, with two expansions. See the [implementation debrief](implementation_debrief.md), which has five questions for John.
- **PR:** none; the issue isn't filed.
- **CI:** started again for `188ff10e03a` on 2027-01-01 and is pending. On the head before it, `7011868b287`, 18 workflows passed, 2 were skipped, 2 failed and docs, integration, integration Selenium and Playwright had no result when the new push replaced them.
  - **API tests:** caused by this branch and fixed by its last commit.
  - **macOS startup:** no macOS runner picked up the jobs, so nothing was tested. Details in the [implementation debrief](implementation_debrief.md#fork-ci).

## Alternatives

- [Original scope](alts/original_scope.md): the links in the sample sheet can't be edited.
- [First expansion](alts/expansion_1.md): **Import** does nothing if a pair lacks its second link.

## Base

`release_26.2` at `520a322803f`. The bug is in 25.1 too, but only 26.2 has the parts this builds on: the fetch monitor keeps the response, and the sample sheet form takes a failed sheet out of the workflow input.
