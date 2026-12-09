# Record the applied tool patch on jobs (dev, database migration)

Agent-to-agent write-up. Target: `dev`. Follow-up to galaxyproject/galaxy#25233 (tool patches, targets `release_25.1`).

## Origin

In his review of #25233, Marius (mvdbeek) asked "whether job records should store the patch that was applied, so that provenance stays answerable". With tool patches, an admin points Galaxy at patch collections that rewrite a tool's XML at load (security and compat fixes) while the tool id and version stay the same. A job records `tool_id` and `tool_version`, and nothing records which patch (collection, file, digest, states) changed what ran. Reruns, job info and exports can't tell a patched run from an unpatched one. The 25.1 admin docs say so outright (`doc/source/admin/tool_patches.md:85-87` on `jmchilton/tool_patches`): "Galaxy does not record on a job whether a patch applied."

John wants a dev issue proposing a database migration that records the applied patch on jobs. The tool request work on dev already saves some of this (see verification), so the issue should build on that and not duplicate it.

## Refs read

- `origin/dev` = `744c4556f8bc` (Galaxy 27.0.dev0; alembic head `185e7c27e597`).
- `jmchilton/tool_patches` = `c30498d7cd6e` (dev + tool patches; merge-base with dev `ce63095e7a8a`, 2026-11-25). The ToolSource/ToolRequest capture code it uses matches dev.
- `jmchilton/tool_patches_25.1` = `bf2b81bb6e37` (#25233's branch). Not read for this; 25.1 has no `tool_source` per-request capture of this shape.

All `file:line` below are on `origin/dev` unless marked "(branch)" for `jmchilton/tool_patches`.

## Verification

### 1. What dev persists about the tool a job or request ran

**Job row.** `Job` (`lib/galaxy/model/__init__.py:1819`) stores `tool_id` (1832), `tool_version` (1833), `galaxy_version` (1834, set at creation in `lib/galaxy/tools/actions/__init__.py:1200`), `dynamic_tool_id` (1835), `tool_request_id` (1862) and `tool_state` (1863). The job has no tool source or tool content hash of its own.

**ToolSource and ToolRequest.** `ToolSource` (`model/__init__.py:1600-1613`, table `tool_source`) has `hash`, `source`, `source_class`, `tool_id`, `tool_version`, `dynamic_tool_id` and `identity_hash`, with `UniqueConstraint("hash", "source_class", "identity_hash")`. `ToolRequest` (`1616-1652`) has a required `tool_source_id` (1635), the captured `request` payload, `state` (async lifecycle) and `request_state` (validity), plus `jobs` (back-populated by `Job.tool_request`). The table dates from migration `7ffd33d5d144` (structured tool state). Migration `28885b317f78` added the identity columns, the tightened unique constraint and `request_state`.

**What goes in `tool_source.source`.** `get_or_create_tool_source` (`lib/galaxy/managers/tool_source.py:32-65`) stores `tool.tool_source.to_string()` (line 35) of the loaded `Tool` object, keyed by sha256 of that string plus the parser class and an identity hash: `("static", tool_id, version)`, or `("dynamic", dynamic_tool.id)` for user-defined tools (68-75). Rows are deduplicated, so every request for the same tool content shares one row. For XML tools, `to_string()` returns `xml_to_string(root)`, computed once in `XmlToolSource.__init__` (`lib/galaxy/tool_util/parser/xml.py:183`, `185-186`), from the tree `load_tool_with_refereces` produced (`lib/galaxy/tool_util/parser/factory.py:105-107`). So it holds **the macro-expanded, parsed XML, not the raw file on disk**. YAML tools store the serialized dict and CWL stores JSON.

**Which paths save it.** Only paths that create a `ToolRequest` save the source. Any tool type is covered (static XML, shed, user-defined/dynamic), but only on these two paths:

- The async tool request API, `POST /api/jobs` (`lib/galaxy/webapps/galaxy/services/jobs.py:278-284`). The tool form uses it by default: `client/src/components/Tool/submit/index.ts` routes to `submitAsync` when `enable_tool_requests` (default `true`, `lib/galaxy/config/schemas/config_schema.yml:4427-4435`) and `enable_celery_tasks` are on and the tool has typed parameters. Otherwise it falls back to legacy `POST /api/tools`. Jobs created by the Celery task are linked through `handle_input_async` → `execute_async(..., tool_request, ...)` (`lib/galaxy/tools/__init__.py:2486-2521`, `lib/galaxy/managers/jobs.py:2413-2415`) → `job.tool_request = tool_request` (`lib/galaxy/tools/execute.py:384-385`).
- Workflow tool steps, best-effort: `_capture_workflow_tool_request_state` (`lib/galaxy/workflow/modules.py:2639`, mint at 2751-2753, called at 3572). The `ToolRequest` is passed to `execute(tool_request=...)` (3617), so the step's jobs link to it.

**Not exposed anywhere.** `tool_request_detailed_to_model` (`lib/galaxy/webapps/galaxy/services/base.py:237-253`) returns the request, state, jobs and implicit collections but not the source. The source is used internally only, to re-derive parameter models (`base.py:210-216`). The model store's job export (`lib/galaxy/model/store/__init__.py:1947-1948`) writes `galaxy_version` and `tool_state` but no tool request or tool source. RO-Crate export has nothing either.

**The saved source is the request-time source, not necessarily what the handler executed.** The Celery `queue_jobs` task rebuilds a `Tool` from the saved string (`lib/galaxy/celery/tasks.py:600-610`, via `cached_create_tool_from_representation` 107-123 → `create_tool_from_representation`). It uses that tool to expand the request and create jobs. The job handler, however, builds the command from its own toolbox: `JobWrapper.__init__` calls `app.toolbox.tool_for_job(job, exact=True, ...)` (`lib/galaxy/jobs/__init__.py:3341`). That function looks the tool up again by `job.tool_id` / `job.tool_version` (or `dynamic_tool`) (`lib/galaxy/tools/__init__.py:968-992`), and `prepare` (`jobs/__init__.py:1464`, `job.command_line` at 1550) runs on that tool. Reruns and remaps resolve the tool the same way.

**Answer to John's question.** Yes, dev saves the tool source per ToolRequest. It is the expanded, parsed source (XML after macro expansion), deduplicated by content and identity, linked to jobs through `job.tool_request_id`. It covers jobs from `POST /api/jobs` (the default tool form path when Celery is on) and from workflow steps whose capture succeeded. It does not cover jobs that never get a ToolRequest (question 3). It records what the submitting process loaded, while the command is built later from the handler's toolbox.

### 2. On `jmchilton/tool_patches`: is the saved source the patched source?

**Yes for ops that change the XML. No patch metadata is saved.**

- Patches are applied right after parsing, in `ToolBox.get_expanded_tool_source` (branch `lib/galaxy/tools/__init__.py:838-857`, `apply_tool_patches(...)` at 853, defined in branch `lib/galaxy/tools/patches.py`).
- `ToolPatchDatabase.apply_patches` (branch `lib/galaxy/tool_util/patches/database.py:352-397`) builds a **new** `XmlToolSource` from the patched tree when any op applied (387-391). Its `to_string()` is therefore the patched, expanded XML; `_string` is computed in `__init__`, so the earlier object's string is not reused. It sets `patched.patch_state = ToolPatchInfo(key, digest, states)` (386, 392).
- `Tool._init` sets `self.patch = tool_source.patch_state` (branch `tools/__init__.py:1560`), and `self.tool_source` is the patched object (branch 1379).
- `get_or_create_tool_source` has the same code on the branch (branch `managers/tool_source.py:35`). It is reached from branch `services/jobs.py:285` and branch `workflow/modules.py:2688`, so both paths **store the patched expanded XML**. Its sha256 differs from the unpatched tool's, so the `tool_source` row differs too. For ToolRequest-linked jobs, `tool_request.tool_source.hash` therefore already tells patched content from unpatched content.
- Cached toolbox. With `tool_patch_paths` set, the store is skipped and files are parsed and patched (branch `tools/__init__.py:877-879`). For a read-only store built with patches, the stored source is already patched, and `patch_state` is taken from the index entry (branch `lib/galaxy/tools/cached_toolbox.py:1661-1662`). Either way, `tool.tool_source.to_string()` is patched.

Gaps on the branch:

1. **No patch identity is persisted.** Galaxy saves no digest, collection name or version, patch file path, states, upstream refs, reproducibility level or policy. From a `tool_source` row you can see that the content differs, but not which patch made it differ.
2. **States that apply no ops are invisible in the source.** When no op applied, `apply_patches` returns the original object with only `patch_state` set (branch `database.py:387-392`). States such as `exposed` (a check failed, so the problem the patch fixes is still present), `already_applied`, `skipped`, `mismatch`, `advisory` and `shadowed` therefore leave `tool_source` byte-identical to an unpatched load.
3. **The Celery worker loses `patch_state`.** The worker rebuilds the tool from the raw string (branch `lib/galaxy/celery/tasks.py:597-606`). `get_tool_source(raw_tool_source=...)` does not re-apply patches (correctly, the text is already patched), and `patch_state` doesn't survive the string round trip. The worker's `Tool.patch` is `None`. **So recording at job creation inside the Celery task (the way `galaxy_version` is set) would miss every async-API job.**
4. **The handler may run a different patch than the request saved.** The handler resolves its own tool (above). If collections change and handlers restart between submission and `prepare`, or web and handler processes run different configs, the saved `tool_source` and the executed command disagree.
5. **The patch digest is not a pure "what changed the XML" hash.** `_digest` (branch `database.py:304-322`) folds in every holder collection's name and version, each matched file's sha256, the script guard result, the supplier's `codes.yml` sha, the policy bytes and the hg changeset for overrides. It changes when policy or advisory text changes even if the ops didn't. It is the right "which patch config" identity, while `tool_source.hash` is the "what XML ran" identity. Both are useful.

### 3. Jobs dev's ToolRequest capture doesn't cover

- Legacy `POST /api/tools` submissions (`lib/galaxy/webapps/galaxy/services/tools.py:517` → `Tool.handle_input` → `execute_sync` with no `tool_request`, `tools/__init__.py:2582`, `2615-2626`). This includes the tool form's fallback (Celery off, `enable_tool_requests: false`, or a tool without typed parameters) and API clients that still post to `/api/tools`.
- Workflow steps where capture is skipped or fails open: skipped conditional steps (`modules.py:2664`), tools without `parameters` (2671), no structural payload (2735), or any persistence error (2762-2769).
- Internal tool executions that don't go through `execute(tool_request=...)`: implicit datatype conversions, set-metadata, data fetch and upload, history import/export, and collection operation jobs run by internal paths. (I didn't trace each one; none of them passes a `ToolRequest`.)
- Job-cache copies and reruns or remaps that go through the legacy path. A rerun from the tool form gets a new ToolRequest only if it is submitted through `/api/jobs`.
- Jobs predating the `tool_source` capture.

## Proposal

### What to record

Per job, the patch state of the tool **the handler prepared the job with**, i.e. `JobWrapper.tool.patch` at `prepare`, the same tool that builds `command_line`:

- `digest`: `ToolPatchInfo.digest`, the patch config identity.
- `key`: the patch key the tool loaded under (`ToolPatchInfo.key`).
- `states`: the full list of `PatchState` dumps (`patches_as_dicts`). Each entry carries `state` (applied, already_applied, mismatch, skipped, advisory, exposed, shadowed), `kind` (python2to3, security, compat), `collection` {name, version}, `path` (the patch file in the collection), the file's `digest`, `upstream` refs, `reproducibility`, `changes_requirements`, `advisory`, `checks` / `failed_checks` and `shadowed`.
- `collections`: `ToolPatchDatabase.collections_summary()`, giving each configured collection's name, version and content digest, plus the `policy` (reproducibility level, requirement_changes) and `galaxy_series`. This answers "which collection version/commit". Collections carry a content digest. Overrides add the hg changeset to the digest, but it isn't stored separately today; see open questions.
- `tool_source_id`: optional FK to the existing `tool_source` row for the handler's (patched, expanded) source, via `get_or_create_tool_source`. It reuses dev's dedup table instead of adding a second source store, and gives exact "what XML ran" for patched jobs on every path, not only ToolRequest paths.

### Where: options

A. **New table `tool_patch_record`, deduplicated, with an FK from `job` (recommended).**
   `tool_patch_record(id, create_time, record_hash UNIQUE, digest INDEX, patch_key, states JSON, collections JSON, tool_source_id FK NULL)`, plus `job.tool_patch_record_id` (nullable FK, indexed). `record_hash` is the sha256 of the canonical JSON of (digest, key, states, collections, tool_source_id). `digest` alone isn't unique enough: the same digest can produce different states if a tool file under the same key changes locally without a version bump, and states depend on the loaded XML. Thousands of jobs of one patched tool share one row, so storage is close to zero and unpatched jobs cost nothing (NULL). Insertion uses the same savepoint and unique-race pattern as `get_or_create_tool_source`. The handler can cache record ids per (tool object, record_hash) so a busy handler doesn't hash per job.

B. Columns on `job` (`tool_patch_digest`, `tool_patch_states` JSON). Simpler, but it repeats a multi-KB JSON payload on every job of a patched tool, on Galaxy's hottest table. Not recommended.

C. Link from `tool_source` (add `patch_digest` / `patch_states` to `tool_source`) and add `job.tool_source_id`. Elegant for ToolRequest jobs, but it couples patch identity to source content. Non-op states (exposed, skipped) would need separate `tool_source` rows with identical source, which breaks the `(hash, source_class, identity_hash)` dedup. It also still needs a new per-job FK. Not recommended, but `job.tool_source_id` on its own could be a separate, broader follow-up (record executed source for every job), and A's `tool_source_id` keeps that door open.

D. A job metric plugin. Metrics are runner and plugin configured, may be disabled, and aren't modelled for structured data or dedup. Not recommended.

**Recommendation: A.** Record at handler `prepare`, because the Celery worker's tool has no `patch_state` and the handler's tool is what ran. Set `tool_patch_record_id` only when `tool.patch is not None`, which covers any matched file, including exposed, skipped or mismatch outcomes that leave the XML unchanged.

### Migration

One alembic revision on top of the dev head (`185e7c27e597` at `744c4556f8bc`):
- create `tool_patch_record` (columns above; JSON via `JSONType`, unique index on `record_hash`, index on `digest`, FK `tool_source_id` → `tool_source.id`);
- add `job.tool_patch_record_id` (nullable, FK, index), using the `galaxy.model.migrations.util` helpers (`create_table`, `add_column`, `create_foreign_key`, `create_index`), as recent migrations do.
- No backfill: older jobs stay NULL. Downgrade drops the column and the table.

### What shows it

- **Job API** (`GET /api/jobs/{id}?full=true`, `ShowFullJobResponse` in `lib/galaxy/webapps/galaxy/api/jobs.py:220`): admins get the full record (digest, states, collections, policy). For non-admins, see open questions. The tool panel API already limits patch states to admins (branch `tools/__init__.py:3127`; `ToolPanelEntry.patches` "present only for admin users") because `exposed` / `advisory` states describe unfixed problems. The job API should follow the same rule, giving non-admins at most a `tool_patched: true` flag and the digest.
- **Job info page** (`client/src/components/JobInformation/JobInformation.vue`): a "Tool patches" row for patched jobs, showing collection name and version, patch file and state per entry for admins, or "Run with an administrator patch to this tool version" for others.
- **Job search API:** an admin-only `tool_patch_digest` filter, and possibly "has any record" / "state = X" filters, so an admin can answer "which jobs ran before or after this fix".
- **Rerun:** Galaxy can only run the currently loaded tool, so a rerun runs today's patch. When the job's `tool_patch_record.digest` differs from the current `tool.patch` digest (including patched ↔ unpatched), the rerun form shows an informational notice: "This tool version was patched (or re-patched) by the administrator since this job ran; outputs may differ." The new job records its own (current) patch record. No attempt to restore an old patch.
- **Workflow invocation and history export (model store):** add the record to `jobs_attrs` in `export_jobs` (`model/store/__init__.py:1947` area) as a nested dict, and on import recreate or deduplicate the `tool_patch_record` row and link it. Invocation reports and step job details get it through the job API.
- **RO-Crate:** add the digest and collection identities as properties of the job's CreateAction or tool entity. Low priority; it can follow.
- **Job cache (`use_cached_job`):** out of scope. #25233 deliberately removed its patch-aware cache rule (branch commit `f3ae4862e37`), so a cached pre-patch job is reused. This record makes a later opt-in rule possible: match `tool_patch_record.digest`, or `tool_source.hash`. See open questions.

### Relation to what dev already has

- Don't add a second store of tool source text. Reuse `tool_source` through `get_or_create_tool_source` for the optional `tool_source_id`.
- `tool_request.tool_source` stays the request-time record. The new record is the execution-time patch identity, available for every job the handler prepares, including legacy `/api/tools`, internal jobs and workflow steps whose capture failed.

## Open questions

1. Should non-admins see anything beyond "patched: yes/no" and the digest? States like `exposed` describe an unfixed problem on a live server, which argues for admin-only detail.
2. Should the record also be written for unpatched jobs when collections are configured (a `collections`-only record with empty states)? That would distinguish "no patch matched" from "patches not configured" and from "pre-migration". It costs one shared row per config, and every job gets an FK.
3. Should the per-job `tool_source_id` cover all jobs (a separate, broader "executed source per job" follow-up), and then should the patch record hang off it?
4. Where should a collection's commit (git or hg) be recorded? `collections_summary` has name, version and content digest. The hg changeset only enters the digest for overrides. Store it explicitly when known?
5. Should job-cache copies (`copied_from_job_id`) inherit the source job's record (what produced the outputs) or record the current tool's?
6. Should a later opt-in `use_cached_job` rule match on `digest` or on `tool_source.hash`? (Not part of this issue.)
7. Should the ToolRequest also carry a request-time patch digest, to flag request versus execution disagreement (gap 4)? Probably not worth it; the execution-time record is what matters.

## Example (non-sensitive)

A site loads collection `site-fixes` 2026.12 with a `compat` patch for the test tool `identifier_single_unsanitized` 1.0.0. Jobs run before the restart have `tool_patch_record_id = NULL`. Jobs after it link to one shared record: `{digest: "ab12…", states: [{state: "applied", kind: "compat", collection: {name: "site-fixes", version: "2026.12"}, path: "patches/_local/identifier_single_unsanitized/1.0.0.yml", …}], collections: [...], policy: {reproducibility: "ordinary_inputs", requirement_changes: true}}`. Rerunning a pre-restart job shows the "patched since this job ran" notice.
