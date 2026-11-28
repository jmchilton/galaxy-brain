# Phase 1 debrief: server components and admin UI

Phase 1 of `plan.md` (sections 2 and 3) is implemented on `tool_security_tooling`, on top of branch 4 `152b652559c`. Pushed head: `3ed62410396`. The work was done by gx_workhorse (Claude Opus 5.5) on 2026-11-28. The branch is pushed to `jmchilton/tool_security_tooling`; the coordinator will rebase it onto branch 4's new head once Q2 lands there.

## Commits

| Commit | What |
|---|---|
| `882e1e5a353` | Baseline tests: stored `StaticReview` payloads round trip and parse; admins get patch states from eager and cached panel entries. |
| `f0e28e9c934` | Branch-4 edits, in one commit so it can move down. It holds `StaticReview.codes`, report mode (`tool_security_review_static_findings`, `reviews_at_load`, `refuses_static_findings`), the freshness token, the config docs, the index schema re-pin, `CachedTool.patch` / `.static_review`, `ToolBox.all_tool_versions()`, and the engine change `ToolPatchDatabase.apply_patches(changeset=)` / `review_patches(tool_path=, changeset=)`. |
| `90b74b30a20` | `galaxy.tool_util.security.assessment`: the models and the library. |
| `4ceb097aa0c` | `galaxy.tools.security_assessment`: assessing the loaded tools. |
| `f3925de95dd` | The admin API (service, router, integration tests). |
| `4ea337f22ca` | Docs: the admin pages section of `doc/source/admin/tool_security_review.md`. |
| `6a24f97e7a4` | Client: the pages, routes, panel links, typed API calls, the regenerated schema and vitest. |
| `3ed62410396` | Fixes from the review (see `subagents/review_phase1.md`). |

## What was built

- **Report mode.** `tool_security_review_static_findings` (default off) reviews tools at load after their patches and keeps the review without refusing; refusal implies it. `reviews_at_load()` now decides `with_static_review`, `reviews_tool`, `static_review_is_current`, the freshness token and severity validation. `check_static_findings` still needs refusal. Switching between report mode and refusal re-populates nothing, and that is tested.
- **`StaticReview.codes`.** It holds the uncheckable codes from `classify()`. Stored reviews without it still parse. `INDEX_SCHEMA_HASH` is re-pinned to `7d7129f523400780be031f72c95ef601`, which discards deployed indexes once.
- **Endpoints**, all `require_admin=True` and tested 403 for regular and anonymous users, in eager and cached toolboxes, refusing and reporting:
  - `GET /api/admin/tool_security[?summary=false]`;
  - `GET /api/admin/tool_security/tools` (filters: `status`, `disposition`, `kind`, `min_severity`, `patched`, `has_codes`, `advisories`, `q`);
  - `GET /api/admin/tool_security/tool?tool_id=&tool_version=`;
  - `GET /api/admin/tool_patches/file?collection=&path=`.
- **Pages** under Admin, Tool Management: "Tool Security Review" (`/admin/tool_security`, `/admin/tool_security/tool`) and "Tool Patches" (`/admin/tool_patches`).

## Decisions and deviations

- **Open questions at their recommended answers.**
  - Q1, report mode: yes, default off.
  - Q3, advisories are a separate category: yes.
  - Q4, both finding kinds, with a kind filter: yes.
  - Q9, no bulk review in the web process: yes.
  - Q10, serve only matched patch files: yes.
  - Q12: only the UI section here. A tool patches admin page belongs on branch 2.
- **Q2 (admin-only `patches` in `/api/tools`): not done here.** The coordinator said it is being done on `tool_patches` and cherry-picked onto branch 4. I had committed it early (`ea4fbd94963`, never pushed) and dropped it from the branch, along with an integration test that relied on the gate. That test (`test_tool_payloads_carry_patch_states_for_admins_only` in `test_tool_security_admin_api.py`: non-admin `GET /api/tools/sec_cleaned` has no `patches`, and the admin one has `applied`) should be added after the rebase, if the branch 2 change does not already cover it. The baseline tests pin only what admins see, so they pass either way.
- **Q11, the Selenium smoke test: not written.** Running it here needs a built client and a browser under the shared lock, which was not cheap on this loaded machine. Vitest and the integration tests cover the pages and API; the smoke test is still worth adding.
- **The API models are in `lib/galaxy/webapps/galaxy/services/tool_security.py`**, not `lib/galaxy/schema/tool_security.py`, because galaxy-schema cannot depend on galaxy-tool-util.
- **`ToolAssessment.dispositions`** is the plan's "disposition per rule", as a `rule -> disposition` dict. `max_severity` and `notes` were added; `review_version` is the stored review's version.
- **Dynamic tools** are listed as `excluded` with "it is a dynamic tool", in the assessment layer only (`DYNAMIC_TOOL`). `review_exclusion` is unchanged.
- **A tool not reviewed at load** gets the dispositions refusal would give it from the review its page runs, with a note.
- **The before/after on a tool's page** is the file on disk now against the source the tool runs. A note says when the file changed since the tool loaded.
- **The off-mode banner** names `tool_security_review_static_findings` but not `galaxy-tool-security-report`, which does not exist until phase 2. Phase 2 can add it to the `v-else` banner in `ToolSecurityList.vue`.
- **Process.** The brain research step was not run; the brief's process list didn't include it, and the plan and its sources were read directly.

## Tests run (final state)

- **Unit.** 1910 passed, 2 xpassed, and 1 failure in `test_sqlite_store.py::test_processes_opening_a_new_store_concurrently_all_succeed`. That test spawns 8 processes and is timing-sensitive under machine load; this branch does not touch it, and it passes on rerun. The suites are security, tool patches, static findings refusal, toolbox, cached tool, `source_store`, `tool_source` scripts, security refusal, the new assessment tests and config.
- **Integration**, one at a time under `flock ~/tool_security/.galaxy-tests.lock`:
  - before the review fixes: `test_tool_security_admin_api.py`, `test_tool_patches.py` and `test_tool_static_findings_refusal.py`, 50 passed. The patches and refusal files were run while the Q2 commit was still in; they are unchanged from branch 4 now.
  - after the review fixes: `test_tool_security_admin_api.py`, 24 of 24 (4 classes × 6 tests) over two runs. The first run showed that Galaxy answers a bad `min_severity` with its usual 400 validation error, not 422, so the test expectation was fixed and the 12 affected tests were rerun.
- **Client.**
  - vitest under node 22.20.0: 30 passed, covering `ToolSecurityList`, `ToolSecurityDetail`, `ToolPatches`, `admin-routes` and `AdminPanel`.
  - eslint and prettier are clean on the changed files.
  - vue-tsc is clean (exit 0) on the final client code.
- **Lint.** ruff, black and isort are clean on the changed files. mypy shows no new errors on the changed lib files (637 before and after on commit 2's files, and 0 in the new modules).

## What phase 2 can reuse

- **`galaxy.tool_util.security.assessment`**:
  - models: `ToolIdentity`, `ToolAssessment`, `FindingModel`, `UncheckableModel`, `ReviewModel`, `PatchReviewModel`, `ToolShedRepositoryRef`, `AssessmentSummary`, `RuleDescription`, `CodeDescription`;
  - constants: `ASSESSMENT_FORMAT_VERSION`, the status constants `REVIEWED`, `NOT_REVIEWED`, `REVIEW_FAILED` and `EXCLUDED`, and the dispositions `REFUSED`, `WOULD_REFUSE` and `BELOW_THRESHOLD`;
  - functions: `review_model(report)`, `patch_review_model(PatchReview)`, `outstanding_rules(severities, threshold, refusing)`, `outstanding_advisories(patch)`, `assessment(identity, *, patch, review, exclusion, threshold, refusing)`, `summarize(assessments)`, `rule_catalog()`, `code_catalog()`, `rule_kind(rule)`, `patched(patch)` and `worst_severity(...)`;
  - `assess_tool_source(tool_source, *, patch_db, guid, tool_path, changeset, threshold, refusing, exclusion, version, detail)`. `exclusion` may be a callable of the patched source. Without `detail`, it skips the review of an excluded tool.
- **`galaxy.tools.security_assessment`**: `assess_tool_file(config, db, path, guid=None, *, detail=False)` for the toolbox report. It patches as the eager toolbox does and applies `review_exclusion` to the patched source. Also `assess_loaded_tool`, `iter_loaded_tools`, `review_mode`, `tool_path` and `source_to_review`.
- **Engine**: `ToolPatchDatabase.apply_patches(tool_source, guid, tool_path, changeset=None)` and `review_patches(tool_source, db, guid, *, tool_path=None, changeset=None)`, for archived trees with no checkout. Both are tested.
- **Report**: the `galaxy.tools.static_findings` predicates `reviews_at_load(config)` and `refuses_static_findings(config)`.

## Open questions for John

1. **Q2 sequencing.** Once the branch 2 gate is on branch 4, should this branch carry the non-admin `/api/tools` integration assertion above, or should branch 2's tests own it?
2. **Commit 2's scope.** The reviewer suggested splitting the branch-4 commit into two: codes plus report mode, which is movable, and the assessment prerequisites (`all_tool_versions`, the `CachedTool` forwarders, `changeset=`), which have no caller in branch 4. It is one commit now, per the brief.
3. **The cached exclusion label.** It reads the indexed, declared `tool_type`. Should the populator persist the load-time exclusion reason on `ToolIndexEntry`? That would mean another index schema bump.
4. **The Selenium smoke test (Q11)**: add it on this branch with a machine that can build the client, or skip it?
