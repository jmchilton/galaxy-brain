# galaxy#25195 — Separate user-facing and infrastructure Galaxy URLs

[Issue](https://github.com/galaxyproject/galaxy/issues/25195)

Emails, notifications, RO-Crate exports and agent/MCP responses build links from `galaxy_infrastructure_url`; proposes request URL → `instance_access_url` → `galaxy_infrastructure_url` (with startup warning) for user-facing, and a user-facing replacement for `config.hostname`. Follow-up to [#25171](https://github.com/galaxyproject/galaxy/pull/25171) and [#25178](https://github.com/galaxyproject/galaxy/pull/25178); filed 2026-12-02, assigned to John, milestone (27.0 suggested) not set.

Open: confirm request-first over `instance_access_url`-first (mvdbeek's #18576 argues the latter, including that it's "messy to determine in what context" a job-finish message belongs); RO-Crate export gets no captured request URL unless the invocation itself records it.
