# Debrief: job tool patch provenance

## Research
- Built from `raw.md` (code walk on `origin/dev` 744c4556f8bc and `jmchilton/tool_patches` c30498d7cd6e).
- Main finding: dev's per-ToolRequest `tool_source` already stores the patched expanded XML, but no patch identity. It covers only ToolRequest jobs, misses patches that apply no ops (`exposed`, `skipped`, …), and records request-time rather than handler-time source. The Celery `queue_jobs` worker loses `patch_state`, so recording has to happen at handler `prepare`.
- Duplicate search on galaxyproject/galaxy ("tool patch provenance job", "job provenance tool source hash", "patch_state job", "tool patches"): nothing related.

## Rewrite
- Turned the agent write-up into a pitch: one-line opener, Context pointing at #25233, a table showing what the job row and `tool_source` can and can't answer, outcomes, a one-paragraph Proposed Approach (deduplicated `tool_patch_record` table + `job.tool_patch_record_id`, set at handler prepare) with detail and open questions in `<details>`, and four alternatives (columns on job, fields on tool_source, metrics plugin, record at job creation).

## Review (one round, subagent)
- Checked the main claims against the code: the capture paths, Celery rebuilding the tool, the handler's `tool_for_job`, no-op `apply_patches`, admin-only patch states in the tool panel, and the docs quote. No pushback.
- Changed: "25.1 admin docs" → "admin docs added in #25233" (they haven't shipped).
- Afterwards: the review question on #25233 was posted from mvdbeek's account but came from an automated multi-agent review, so the opener now says "A review on that PR asked" and doesn't @-mention him.
- Not checked: smaller design details (the `PatchState` field list, the column list).

## Recommendation
Post it. It is a real gap that #25233's own docs admit, and it needs a migration plus API and UI work, so it deserves its own issue. Assign John, since it comes out of his tool patches branch. Suggested status: `queued` (it depends on #25233 merging and then forward-porting to dev).
