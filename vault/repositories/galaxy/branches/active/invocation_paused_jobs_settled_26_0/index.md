---
upstream_base_branch: release_26.0
parent_branch: invocation_failed_jobs_text_26_0
related_records: galaxy/issues_incubator/invocation_page_paused_jobs_as_running
---
# Treat a run with only paused jobs left as settled on the invocation page

- [Open PR](https://github.com/jmchilton/galaxy/compare/invocation_failed_jobs_text_26_0...jmchilton:galaxy:invocation_paused_jobs_settled_26_0?expand=1)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/invocation_paused_jobs_settled_26_0)
- [Prepared issue](../../../issues_incubator/incubating/invocation_page_paused_jobs_as_running/index.md) (not filed)
- [Implementation debrief](implementation_debrief.md), with the decision and the questions for John

## Status

- **Branch:** finished and tested at `57cdf26f113`, but waiting for John to decide whether one small fix for the page's second polling loop goes in.
- **PR:** none; the issue isn't filed, and the parent branch goes first.
- **CI:** still running on the fork for this head.

## Decisions

- **Based on `invocation_failed_jobs_text_26_0`,** because both change the same page and its **Debug** tab.
- **"Paused" counts as settled, not as finished.** Tabs and wording treat such a run as over. **Cancel** and polling still treat its jobs as unfinished.
- **Three choices from the prepared issue, not confirmed by John:** poll every 10 seconds while only paused jobs are left, keep **Cancel**, and enable **Report** and **Export**.
- **Scope expanded twice:** the **Steps** tab and opened steps follow when jobs are resumed or cancelled. Then two changes for every run: steps with jobs left to run say "queued", and only opened steps load their details. The versions before each are [`alts/original_scope.md`](alts/original_scope.md) and [`alts/first_rescope.md`](alts/first_rescope.md).
- **Code from 26.2 where it exists:** `stepJobSummaryLookup`, `rerunWhileBusy`, and no timer of its own in the diagram.
- **Separately tracked:** the server keeps a plain step linked to its old job after a successful rerun, so the page still says "1 failed".
