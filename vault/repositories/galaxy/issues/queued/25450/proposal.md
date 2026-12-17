# Record on jobs which tool patch applied to the tool they ran

Jobs should record which tool patch, if any, changed the tool they ran, so job info, reruns and exports can tell a patched run from an unpatched one.

## Context

A follow-up to 🔀 #25233 (tool patches for older tool versions, targeting 25.1). A review on that PR asked whether job records should store the applied patch so provenance stays answerable. This issue proposes that for `dev`.

## The problem

With tool patches, an admin rewrites a tool's XML at load time (security, compat or Python 2→3 fixes) while `tool_id` and `tool_version` stay the same. The job row records only those two fields, so two jobs can look identical and still have run different commands. The admin docs added in #25233 say: "Galaxy does not record on a job whether a patch applied."

Dev already saves some tool source per `ToolRequest`, but that doesn't answer the question:

| Question about a job | Job row | `tool_request.tool_source` on dev |
|---|---|---|
| Did the XML that ran differ from the unpatched tool? | ❌ | ⚠️ only for jobs with a ToolRequest |
| Which patch collection, version and file changed it? | ❌ | ❌ |
| Did a patch match but change nothing (`exposed`, `skipped`, `mismatch`, …)? | ❌ | ❌ the source is byte-identical |
| Is it what the job handler actually ran? | ❌ | ⚠️ it is the source at request time |

⚠️ = partial; see details.

<details><summary>Why <code>tool_source</code> on dev isn't enough</summary>

- `get_or_create_tool_source` (`lib/galaxy/managers/tool_source.py`) stores `tool.tool_source.to_string()`, the macro-expanded XML, deduplicated by hash. On the tool patches branch that string is the patched XML, so its hash differs from the unpatched tool's. That's useful, but it carries no patch identity.
- Only jobs created through a `ToolRequest` link to it: `POST /api/jobs` (the tool form's default when Celery and `enable_tool_requests` are on) and workflow tool steps whose request capture succeeded. Legacy `POST /api/tools` jobs, the tool form's fallback path, internal jobs (conversions, set-metadata, uploads) and workflow steps where capture is skipped or fails get no `tool_source`.
- When no patch op applies, patching returns the original source with only `patch_state` set. States like `exposed` (a check failed, so the problem the patch fixes is still present) leave no trace in the source.
- The Celery `queue_jobs` task rebuilds the tool from the saved string, which loses `patch_state`, so recording at job creation there would miss every async-API job. The job handler then builds the command from its own toolbox (`JobWrapper` → `toolbox.tool_for_job`). If patch collections change and handlers restart in between, the saved source and the executed command disagree.
- Nothing exposes `tool_source` in the job API, job info page or model store export.

</details>

## Desired outcome

- An admin can see which patches (collection name and version, patch file, state) applied to any job's tool, and can search for jobs that ran before or after a given fix.
- Users can see that a job ran a patched tool, without detail about unfixed problems.
- Rerunning a job whose patch state differs from the current tool shows a notice that outputs may differ.
- History and invocation exports carry the record.

## Proposed Approach

Add a deduplicated `tool_patch_record` table and a nullable `job.tool_patch_record_id`, set when the handler prepares the job from the tool that builds `command_line`, whenever that tool has patch state. Thousands of jobs of one patched tool share one row, and unpatched jobs cost nothing.

<details><summary>Approach in detail</summary>

**Table.** `tool_patch_record(id, create_time, record_hash UNIQUE, digest INDEX, patch_key, states JSON, collections JSON, tool_source_id FK NULL)`.

- `digest`: `ToolPatchInfo.digest`, the patch configuration identity (collections, matched files, policy).
- `states`: every `PatchState` (state, kind, collection, path, file digest, upstream refs, reproducibility, checks).
- `collections`: `collections_summary()`, with each configured collection's name, version and content digest, plus policy.
- `tool_source_id`: the handler's patched, expanded source, through the existing `get_or_create_tool_source`. This reuses dev's dedup table instead of adding a second source store.
- `record_hash`: sha256 of the canonical JSON of the above. `digest` alone isn't unique, because states depend on the loaded XML.

**Migration.** One alembic revision: create the table and add `job.tool_patch_record_id` (nullable, FK, indexed) with the `galaxy.model.migrations.util` helpers. No backfill; older jobs stay NULL.

**Recording.** In `JobWrapper.prepare`, if `self.tool.patch is not None`, get or create the record (same savepoint and unique-race pattern as `get_or_create_tool_source`, with a per-tool cache of record ids) and link it.

**Display.**
- `GET /api/jobs/{id}?full=true`: the full record for admins; for others, a `tool_patched` flag and the digest. This matches the tool panel API, which already limits patch states to admins.
- Job information page: a "Tool patches" row.
- Job search: admin-only filter on patch digest.
- Rerun form: a notice when the job's digest differs from the current tool's.
- Model store `export_jobs`: write the record into `jobs_attrs`, and recreate or deduplicate it on import. RO-Crate can follow later.

**Out of scope.** A patch-aware `use_cached_job` rule (#25233 removed one on purpose); this record makes an opt-in one possible later.

</details>

<details><summary>Open questions</summary>

1. Should non-admins see more than the flag and digest?
2. Should jobs get a collections-only record when patches are configured but none matched, to tell "no patch matched" from "patches not configured"?
3. Should `job.tool_source_id` cover all jobs as a broader "executed source per job" follow-up?
4. Should a collection's git or hg commit be stored explicitly?
5. Should job-cache copies inherit the source job's record or record the current tool's?

</details>

## Alternative Approaches

Patch columns directly on `job` are simpler but repeat a multi-KB JSON payload on every job of a patched tool, on Galaxy's busiest table. Putting patch fields on `tool_source` breaks its content dedup for patches that apply no ops and still needs a per-job link. A job metrics plugin can be disabled and isn't built for structured, deduplicated data. Recording at job creation misses async-API jobs, because the Celery worker's tool has no patch state.

<details><summary>Alternatives In Detail</summary>

### Alternative: Columns on `job`

<details><summary>Description</summary>

#### Details

Add `tool_patch_digest` and `tool_patch_states` (JSON) to `job`.

#### Why the proposed approach is preferred

The states payload is identical for every job of a patched tool. Repeating it per row grows Galaxy's largest table for no gain, while a deduplicated table costs one FK.

</details>

### Alternative: Patch fields on `tool_source`, plus `job.tool_source_id`

<details><summary>Description</summary>

#### Details

Add `patch_digest` and `patch_states` to `tool_source` and link every job to its executed source.

#### Why the proposed approach is preferred

It couples patch identity to source content. States that change nothing (`exposed`, `skipped`) would need separate rows with identical source, breaking the `(hash, source_class, identity_hash)` constraint. A per-job FK is needed anyway. The proposed `tool_source_id` on the patch record keeps a broader executed-source follow-up open.

</details>

### Alternative: Job metrics plugin

<details><summary>Description</summary>

#### Details

Emit patch digest and states as job metrics.

#### Why the proposed approach is preferred

Metrics are configured per runner and can be turned off, so provenance would depend on deployment config. They store flat values, not deduplicated structured records, and aren't exported with histories.

</details>

### Alternative: Record at job creation

<details><summary>Description</summary>

#### Details

Set the record when the job is created, as `galaxy_version` is.

#### Why the proposed approach is preferred

The Celery `queue_jobs` task rebuilds the tool from a string and loses `patch_state`, so every async-API job would be missed. It also records what the submitting process loaded, not what the handler ran.

</details>

</details>
