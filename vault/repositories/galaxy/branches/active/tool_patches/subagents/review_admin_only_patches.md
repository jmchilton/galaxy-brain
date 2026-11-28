# Review: `patches` in tool panel entries is admin-only

I acted on nothing. The review (Sonnet, short) found no blockers and no should-fix items in `92edd802ddb` ("Show tool patch states to admins only") or in its cherry-pick onto `tool_patches_static_findings`, `2a259301e17`. The reviewer's shell broke midway (the shared temp volume hit its quota), so it could not run tests or grep branch 4. I covered those parts myself: the unit and integration tests ran on both branches, and a grep of branch 4 finds no other site that puts patch states or static findings into a tool payload.

Not acted on:

- **The schema description line for `tool_patch_paths` is a few columns longer than its neighbours.** The regenerated `galaxy.yml.sample` and `galaxy_options.rst` wrap it correctly, so only the source YAML is uneven. That isn't worth a new commit on two pushed branches.
- **The admin gate is repeated in the eager and the cached `to_panel_entry`.** Both put `patches` next to the existing `config_file` gate, which is the same pattern, so a shared helper isn't needed.
- **Two `MagicMock(user_is_admin=True)` calls in `test_cached_tool.py` could be hoisted.** This is cosmetic.
- **Points the reviewer couldn't confirm, which I checked.** `mock_trans(has_user=False)` exists and is non-admin. `TestToolPatchAppliedCachedToolbox` subclasses `TestToolPatchApplied`, so the new integration test runs in both toolbox modes. The merged `test_cached_tool.py` conflict on branch 4 keeps both the new tests and branch 4's `test_materializing_keeps_a_current_review_and_reviews_an_entry_without_one`.

<details>
<summary>Full review</summary>

**Q1. Other paths that serialize patch state to non-admins: none on `tool_patches`.**
- A lib-wide grep for `patches_as_dicts`, `.patch`, `patch_state`, `PatchState` and `"patches"` finds two serialization sites, `Tool.to_panel_entry` and `CachedTool.to_panel_entry`. Both are now admin-gated.
- Every other use of `.patch` reads a boolean or a digest, not a payload: `patch_blocks_job_cache` in `Tool`, `api/jobs.py` and `services/jobs.py`, and the digest read in `tools/patches.py`.
- `Tool.to_dict` and `CachedTool.to_dict` both go through `to_panel_entry`, including the `CachedTool.to_dict` fallback on `ToolMaterializationError`. `to_json` (tool build) doesn't include patches. Search returns ids only. `list_tools` and `to_panel_view` go through `get_tool_to_dict`.
- Client: nothing in `client/src` reads `patches` from tool payloads.
- Branch 4: both `to_panel_entry`s match the fix. No static-findings data goes into those payloads, and refusals show up only in job output.

**Q2. The cache split is sound.** `get_tool_to_dict` (`tool_util/toolbox/base.py`) picks `_tool_to_dict_cache` or `_tool_to_dict_cache_admin` on `trans.user_is_admin` alone. The panel entry now depends on `trans` only through `user_is_admin`. Both caches are cleared together, `tool_help=True` skips the cache, and anonymous callers aren't admins.

**Q3. Tests.**
- `test_toolbox.py::test_tool_patches_shown_to_admins_only` covers a user, an anonymous caller and an admin. It checks `to_panel_entry`, `to_dict` and `toolbox.to_dict`, with the callers interleaved so the cache is exercised.
- `test_cached_tool.py::test_to_panel_entry_shows_patches_to_admins_only` covers `None`, a user and an anonymous caller.
- `test_cached_tool.py::test_cached_toolbox_caches_patches_for_admins_only` interleaves the callers on `get_tool_to_dict`.
- `test_tool_patches.py::test_patch_states_are_shown_to_admins_only` covers the show endpoint and both index endpoints (`in_panel` true and false) for a user, an anonymous caller and an admin.
- Each of these fails without the fix. I confirmed that for the three unit tests by running them with the fix stashed.

**Q5. Style and docs.** These are the nits listed above. The comment in `entry.py` is accurate.

Verdict: correct and complete. It closes the only two serialization sites, the cache split is sound, and the tests pin the behaviour.

</details>
