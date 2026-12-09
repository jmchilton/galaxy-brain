- `kind/enhancement` — extends the tool patches feature (#25233) with job provenance; not a bug, and builds on existing job/tool_source records.
- `area/jobs` — the record hangs off jobs and is set in the job handler.
- `area/database` — new table and job column via an alembic migration.
- `area/tool-framework` — tool patch state comes from the tool loading framework.

`area/API` and `area/UI-UX` are touched (job API, job info page) but not central.
