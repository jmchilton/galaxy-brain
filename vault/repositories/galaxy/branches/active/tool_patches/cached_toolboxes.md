# Tool patches with cached toolboxes: findings and proposed changes

This answers John's acceptance criterion: "A clear, documented picture of how patching works with cached toolboxes". It also covers the artifact page's open item for branch 2, "split engine + eager loading from the cached store". The work was research only: neither branch was changed.

- **Branches read.** `tool_patches` at `92edd802ddb` and `tool_patches_static_findings` at `2a259301e17`, both 2026-11-28 and both after the admin-only `patches` commit.
- **The write-up.** `docs/galaxy_caching.md` in the tool patch collection repository (tool-patches-private). It covers what admins should expect, the mechanism, a table of the cache layers and the cost. It is linked from `README.md` and `docs/format.md`.
- **Security.** The security impact of P1 and P2 is in a private report, as `SECURITY_REPORTS.md` requires. The coordinator has the path.

## The picture in short

**Eager toolbox** (the default):
- Every process loads its collections once, at startup, and patches each tool as it parses it (`ToolBox.get_expanded_tool_source`).
- The `ToolCache` keeps patched `Tool` objects by file path, invalidated by the tool file's mtime and md5 and by macro mtimes.
- A toolbox reload, a tool reload, or a shed install or update re-parses only new or changed tool files, with the startup collection.

**Cached toolbox:**
- Whichever process populates writes patched sources to the shared store (the populator's `process_tool`), with the patch state on the index entry.
- Every process loads that source and state. Loading does no patch work.
- The freshness token folds in the patch database `token()`: collection digests, policy, series and `ENGINE_VERSION`. A changed collection or policy is therefore a stale store at the next start or reload, and the incremental populate re-parses only the tools whose patch digest changed (`indexed_patch_is_current`).

**Read-only stores** are trusted as published, and local collections never apply to them.

**Celery workers** have no toolbox. `queue_jobs` rebuilds tools from the request's patched source text without the patch state, so the web process decides the job cache, and the handler builds commands and checks refusals from its own toolbox.

**In-place shed updates** are handled: the changeset is read from `.hg/dirstate`, cached per repository by the dirstate's mtime, size and inode, and the updating process re-indexes the repository's tools.

**Branch 4's static review** runs on the patched source, at the point where patching happens:
- In cached mode it is stored on the index entry next to the patch.
- The same fast-path conditions bind it to that patched source: file md5, stored hash, patch digest and review version.
- So a reverted patch reverts the review with it. This was verified, and it fails closed when the unpatched source has findings.

`tool_cache_data_dir`, the old persistent tool document cache, no longer exists on this base. The tool source store replaced it.

## Proposed changes

Each item below names the file, the change, and the test that would pin it. Every `test_gap_*` test passes today, so it pins the current behaviour; each proposed test inverts its assertion. The scratch tests are in `~/tool_security/cached_toolboxes/`. On branch 2, `test_patch_cache_layers.py` passes 7 of 7. On branch 4 the same file plus `test_branch4_review_follows_patch.py` pass 9 of 9.

**P1. Cached mode: a process that has not restarted rewrites the store with its old collection, including when it only loads a tool. Branch 2.**
- *What happens.* The ping-pong during a rolling restart is already a known, accepted limitation. Two parts of it are new:
  - It needs no toolbox reload. `CachedToolBox._load_tool_on_demand` finds that the stored row's hash differs from its in-memory entry and self-heals through `_populate_adhoc_path`, then `index_tool_files`, then `populate_for_paths(app.config, ...)`. That call re-patches with the old collection and broadcasts the result.
  - The partial populate stamps the old process's `freshness_token` and `tool_patch_collections` on the whole index. Restarted processes then serve the reverted rows until the next start or reload of some process, so the store does not converge when the restart finishes.
- *Change.* In `lib/galaxy/tools/source_store/populator.py`, `_populate_store_inline_unlocked`, before writing:
  1. If the previous index's `tool_patch_collections` differs from this process's `collections_summary()`, load a fresh database from `config.tool_patch_paths`. That costs one walk and one hash, 0.5-2 s, on a rare path.
  2. If the collections on disk match the index, this process is stale. Write nothing and log an error asking for a restart.
- *Test.* Invert `test_gap_unrestarted_self_heal_reverts_one_tool_and_stamps_its_token`: the row and the token stay as they were, and an error is logged. Keep `test_gap_unrestarted_process_reverts_the_store_to_its_collection` for the reload path.
- *Doc fix in the records.* The rescope debrief and its review name long-lived Celery workers as part of the skew. Celery workers don't load tools; the processes that matter are web workers, job handlers, workflow schedulers and `populate_store.py --watch`.

**P2. An edited patch file is skipped on its first use after startup. Branch 2.**
- *What happens.* `PatchCollection` hashes every file at startup, for the summary line and the token, but parses each one only when a tool first needs it. `_parse` skips a file whose bytes changed since the hash. A tool that first loads after an in-place `git pull` or `pip install` of the collection gets neither the old patch nor the new one. In cached mode that unpatched source is then written to the store for every process.
- *Change.* In `lib/galaxy/tool_util/patches/collection.py`, keep the bytes `file_sha256` reads and parse `load()` from them. A process then applies exactly the collection it started with. It costs memory about the size of the collection (7.9 MB today) and no extra I/O.
- *Test.* Invert `test_gap_file_edited_after_startup_hash_drops_patch_on_first_load`: the startup content is applied.
- *Admin mitigation, documented.* Deploy each collection version to its own directory behind a symlink. Galaxy resolves the root with realpath (`test_symlink_switch_keeps_a_running_process_on_its_version`).

**P3. The cached toolbox's tool LRU is keyed without the patch state. Branch 2, low.**
- *What happens.* `_tool_object_cache` is keyed by `(id, version, source_hash)`. An index entry whose patch state changes while its content stays the same keeps the old `Tool.patch`: for example, a patch reclassified from `rejects_inputs` to `ordinary_inputs`, which changes `patch_blocks_job_cache`. This only arises in the P1 window, because a restart empties the LRU.
- *Change.* In `lib/galaxy/tools/cached_toolbox.py`, `_load_tool_on_demand`, add `entry.patch.digest` to the cache key. Alternatively, treat a hit whose `patch` differs from the entry's as a miss.
- *Test.* Invert `test_gap_lru_keeps_old_patch_state_when_only_the_state_changed`.

**P4. `REVIEW_VERSION` is Galaxy's `VERSION`. Branch 4, low.**
- *What happens.* Stored reviews survive analyser changes that don't bump the version.
- *Change.* This is already proposed as "an analyser digest in `REVIEW_VERSION`" in `../tool_patches_static_findings/scope_evaluation.md`. This review supports it.
- *Test.* A populate fast-path test in which only the analyser digest changes, and the review is redone.

**P5. Read-only stores ignore local security patches. By design; branch 2, docs and logging.**
- *Change.* In `CachedToolBox._log_read_only_tool_patches`, log at WARNING, not INFO, when a local collection has a patch file for a key that a read-only store serves with different published collections. Say so in `doc/source/admin/` next to `tool_patch_paths`.
- *Test.* A unit test with a read-only member index whose `tool_patch_collections` differ, and a local key match, asserting the warning.

**Not a gap, but worth knowing.** The eager `ToolCache` doesn't track the changeset. An in-place update that changes which override applies, while changing neither the tool file nor its macros, keeps the old patch in processes other than the updating one. This is unlikely, because overrides exist where content differs. No change is proposed.

## Cost (scratch benchmark, shared machine)

- **Collection.** 1474 files, 7.9 MB. Loading it takes 0.4-0.6 s. Hashing it takes 0.8-2.0 s per process at startup, mostly I/O.
- **Sample.** 362 corpus tools, of which 13 had a patch file for their version and 12 were applied.
- **Per tool.** About 7 µs without a patch file, and about 4 ms when patched, against a 15 ms median to parse a tool and build the `Tool`. A patch file's first use adds about 20 ms, once.
- **Cached toolbox.**
  - A cold populate of 343 tools took 19.5 s with patches and 19.7 s without: no measurable difference.
  - An incremental populate with nothing changed took 0.2-0.3 s without patches and 0.9-1.5 s with them, the difference being the one-time load and hash.
  - Loading a tool from the store does no patch work.
