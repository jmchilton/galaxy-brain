---
related_records:
  - galaxy/issues_incubator/invocation_page_hides_failed_jobs
  - galaxy/branches/invocation_failed_jobs_text_26_0
  - galaxy/branches/invocation_paused_jobs_settled_26_0
---
# Invocation page has no Debug tab when a failed job leaves later jobs paused

The page takes paused jobs as still running, so the Debug tab never appears, Report and Export stay disabled and polling never stops. **Recommendation:** post. A fix should build on [`invocation_failed_jobs_text_26_0`](../../../branches/active/invocation_failed_jobs_text_26_0/index.md), which should land first. See the [debrief](debrief.md).
