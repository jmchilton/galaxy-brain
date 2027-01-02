---
upstream_base_branch: release_26.2
related_records:
  - galaxy/issues_incubator/fetch_failed_download_reported_as_success
  - galaxy/branches/run_form_keeps_chosen_dataset_26_1
  - galaxy/issues_incubator/sample_sheet_refused_values
---
# Import forms report downloads that failed

- [Open PR](https://github.com/galaxyproject/galaxy/compare/release_26.2...jmchilton:galaxy:fetch_import_failures_26_2?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/fetch_import_failures_26_2)
- [Prepared issue](../../../issues_incubator/incubating/fetch_failed_download_reported_as_success/index.md) (not filed)

## Status

- **Branch:** polished and ready for final review, head `e85cfeab9c8`, 17 commits. See the [polish debrief](polish_debrief.md). The [implementation debrief](implementation_debrief.md) has five questions for John, and the polish debrief one more.
- **PR:** none; the issue isn't filed.
- **CI:** started again for `e85cfeab9c8` on 2027-01-01 and is pending. Playwright, integration and integration Selenium have never finished on this branch. The two failures on `7011868b287` are [explained](polish_debrief.md#fork-ci): one is fixed, and for the other no macOS runner picked up the jobs.

## Final review

- [PR description](pr_description.md)
- [Title options](pr_titles.md)
- [Labels](pr_tags.md)
- [Checklist](pr_checklist.md)
- [Polish debrief](polish_debrief.md)

## Alternatives

- [Original scope](alts/original_scope.md): the links in the sample sheet can't be edited.
- [First expansion](alts/expansion_1.md): **Import** does nothing if a pair lacks its second link.

## Base

`release_26.2` at `520a322803f`. The bug is in 25.1 too, but only 26.2 has the parts this builds on: the fetch monitor keeps the response, and the sample sheet form takes a failed sheet out of the workflow input.
