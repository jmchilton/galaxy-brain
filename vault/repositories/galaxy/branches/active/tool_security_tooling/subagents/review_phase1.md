# Review debrief: phase 1 (server components and admin UI)

A normal review subagent (Claude Opus 5.5, `REVIEW_FOCUS.md` and the plan) reviewed `152b652559c..6a24f97e7a4`. It found no blockers and no security issues, and wrote no private report. I acted on most of its findings in one commit ("Act on the phase 1 review").

These were acted on:

- **Per-request cost.** The patch-file endpoint, and the matched-file counts in the overview, now read `tool.patch` over the loaded tools directly, so they no longer build an assessment for every tool. `GET /api/admin/tool_security?summary=false` skips the counts, and the tool page uses it. Opening a tool's page now costs the one review.
- **Before/after from mixed sources.** The detail view re-patches the file on disk with the configured collections. When the result differs from the source the tool runs, it adds a note that the file changed since the tool loaded. A tool with no file gets a plain note, not "The tool file None is gone".
- **`review_version` in the UI.** The list page names the Galaxy version whose analyser made the reviews, as the docs say it does.
- **List scale.**
  - The list is paged at 50 rows.
  - An older filter's answer can no longer replace a newer one's.
  - A later successful load clears the error.
  - The overview and the list load in parallel.
- **Mode off showing `reviewed`.** A stored review counts only while tools are reviewed at load, so a read-only store built with reviews no longer lists `reviewed` on a server that reviews nothing.
- **Narrow typing.** `min_severity` is a `Literal` of the severities, so FastAPI validates it (Galaxy answers its usual 400 validation error) instead of a hand-made check.
- **Wasted review.** Without detail, `assess_tool_source` checks the exclusion before reviewing, so a tool left out is not reviewed. This matters for phase 2's CLI.
- **Docs and nits.**
  - The exclusion of a cached tool reads the declared `tool_type`; this is now documented on `assess_loaded_tool`.
  - The docstring of `outstanding_advisories` says a mismatched unit with a file advisory gives two states.
  - The overview carries `assessment_format_version`.
  - Page roots are `<section>`.
  - The stray space in the patch-file summary is gone.
  - The route props are coerced to strings.
  - The cached-versus-file test is renamed to what it compares.

These were not acted on:

- **Split commit 2.** The reviewer wanted `ToolBox.all_tool_versions`, the `CachedTool` forwarders and the `changeset=` arguments moved out of the commit meant for branch 4. My brief asked for all of those in that one early commit, so they stay. Splitting it later is easy.
- **Cached exclusion from the declared `tool_type`.** I documented it but did not persist the load-time exclusion on `ToolIndexEntry`, since that would be another index schema bump in branch 4 code. The difference shows only for a tool without a stored review whose `<type>` element overrides `tool_type="interactive"`, and the detail page reads the materialized tool.
- **Helper reuse.**
  - `security_refusal.tool_file` and `static_findings._patched` live in the shared commit S'' and in branch 4. Generalizing or re-importing them from this branch's tool-util module would reach into code that sits below this branch.
  - The third copy of the rebuild-after-`mem_optimize` logic (`source_to_review`) could become one parser helper with the two in `abstract_tool.py`. I left it for a cleanup.
- **isort in the baseline commit.** One import in `test_cached_tool.py` is out of order in `882e1e5a353`; commit 2 fixes it. Rewriting it would conflict with commit 2, and the coordinator will rebase this branch anyway.
- **Component name.** `ToolSecurityBadges` renders one badge, as the plan names it.

<details>
<summary>Full review</summary>

Summary: no blockers, no security issue. All four new endpoints are `require_admin=True`. The patch-file endpoint serves only paths in `PatchCollection.paths()` that a loaded tool matched.

Tests the reviewer ran:
- 491 unit tests over assessment, refusal, `patch_review`, `static_findings`, index versions, freshness, `tool_patches`, `cached_tool` and `populate_store::TestStaticReview`: all pass.
- 27 vitest tests under node 22.20.0: all pass.
- ruff and mypy are clean on the new files.
- Commits 1 and 2, archived alone, pass their own tests.

Should-fix:
1. Commit 2 also carries `all_tool_versions`, the `CachedTool` forwarders and the `changeset=` arguments, which nothing in branch 4 calls. Split it into codes and report mode, and assessment prerequisites.
2. Some requests do a full pass over every loaded tool when they need one tool or only the static text:
   - the detail page's overview fetch (`ToolSecurityDetail.vue:64-66`, `services/tool_security.py:190-202`);
   - `patch_file()` calls `_assessments()` (`:261`);
   - the Tool Patches page makes three such passes.

   Build `_matched_files` from `tool.patch` directly, and serve the catalogs without the summary.
3. A cached tool's exclusion uses the entry's declared `tool_type` (`security_assessment.py:115`, `cached_toolbox.py:188`, `populator.py:891-892`). Persist the reason, read the absence of a review as excluded, or at least comment and test it.
4. `_patch_review` (`security_assessment.py:184-197`) mixes the file on disk now with the source loaded. Re-patch and compare, or note it. "The tool file None is gone" when the path is None.
5. `review_version` is never shown, though the docs say it is.
6. The list page:
   - has no pagination at about 10k tools;
   - has no stale-response guard (`:218`);
   - never clears `errorMessage` (`:204-206`);
   - loads its two requests one after the other.
7. Helpers are copied rather than reused:
   - `tool_path` copies `security_refusal.tool_file`;
   - `assessment.patched` copies `static_findings._patched`;
   - `source_to_review` is a third copy of the `mem_optimize` rebuild.

Nits:
- An isort order in the baseline commit.
- `min_severity` should be a `Literal`.
- Mode off can still show `reviewed` from a read-only store; gate on `reviews_at_load` (`:130`).
- A stray space in `ToolPatches.vue`.
- `aria-labelledby` on `div`s.
- Detail route props can be undefined or arrays.
- A test name says "eager" but compares against `assess_tool_file`.
- Duplicate advisory rows for a mismatched unit with a file advisory.
- `ASSESSMENT_FORMAT_VERSION` is in no payload.
- `assess_tool_source` reviews excluded tools without detail.
- `ToolSecurityBadges` renders one badge.

Checked and found correct:
- Admin-only, with 403 tests for regular and anonymous users on every endpoint.
- `to_panel_entry` / `ToolPanelEntry.patches` are untouched.
- The new `CachedTool` properties are read only by admin code and by job code that already materializes.
- Patch-file paths are whitelisted, and `root` is a realpath.
- Listing never runs the analyser or materializes: `CachedTool` has no `__getattr__`, and there is a spy test.
- The status and disposition logic matches `check_static_findings`.
- Stale reviews and exclusions are handled.
- Dynamic tools are labelled excluded only in the assessment layer.
- Report mode, the freshness token, `static_review_is_current`, the severity validation and old payloads without `codes` are right.
- The detail path materializes through the LRU, reviews the rebuilt source identically, and handles a missing file.
- `galaxy.version` ships in galaxy-util, so tool-util can import it.
- The schema.ts change only adds lines.
- The client tests check real behaviour.

</details>
