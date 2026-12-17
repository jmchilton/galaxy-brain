# galaxy#25450 — Record on jobs which tool patch applied to the tool they ran

[Issue](https://github.com/galaxyproject/galaxy/issues/25450)

Dev follow-up to #25233: a deduplicated `tool_patch_record` table plus `job.tool_patch_record_id`, set at handler prepare, so job info, reruns and exports show which tool patch ran. Proposal reviewed; recommend posting, assigned to John, status `queued`. See [proposal](proposal.md), [debrief](debrief.md), [raw](raw.md).
