# Review: script_sha256 guards and advisories on applied patches

**Acted on (implementer, 2026-11-29):** items 1, 2, 4, 5, 6, 8 and part of 9, plus the API change from item 3. They were folded into the guard commit, which is now `20e8edcb227` (was `f9de6735fd6`). The log commit was replayed on top as `1df19d85df7` (was `90f8c06fcc2`).
- **Item 1.** The watched scripts no longer sit on `ToolPatchInfo` as a pydantic private attribute, which broke equality between fresh and stored states. They ride on the tool source as `patch_watched_files`, and the Tool copies them for the ToolCache. A test checks that a stored state equals a fresh one.
- **Item 2.** A file whose parsed `script_sha256` is missing from its raw bytes, such as an escaped YAML key, is refused as invalid. The byte pre-check is therefore exact. A test covers the escaped key, and another covers both orders, load first and digest first.
- **Items 4 and 5.** The engine records the signature of the file it hashed, taken with `fstat` on the open file. The signature is device, inode, size, mtime and ctime. The ToolCache compares against that signature, so a write between the hash and the cache insert is caught.
- **Item 6.** The engine stats the file before opening it, and only opens a regular file. It also checks that the opened inode is the one it stat'ed. A directory now reads "is not a regular file", like a FIFO.
- **Item 8.** A unit test checks that the fixture's pinned sha256 equals the tool file's, so a failure explains itself.
- **Item 9.** Added tests for an override whose guard fails and falls back to the version file, the two call orders, and, in the ToolCache, a missing script that reappears.
- **Item 3.** `digest_for` takes `tool_dir` as a keyword. The chain engine on `tool_security_tooling` is fixed in the tooling commit after the rebase.

**Not acted on:**
- **Item 7 (database lint is laxer than Galaxy; L-script doc stale).** These are the database's files, which this task must not touch. The item goes to the coordinator. None of the 4 real guard files is affected.
- **Item 9, partly (a populator no-op rescan test).** The cause is pinned by the equality test instead.
- **Item 10 (move the mismatch log test to the baseline commit).** The test pins the unchanged mismatch case, which the brief asked for. It stays next to the change it guards. **Question for John:** should an applied unit warn only for `must_fix` advisories? The brief asked for a warning, so every such unit warns.

The change matches the database checker's semantics, except that Galaxy fails closed without a tool directory, and its path rule is stricter. There are no blockers. TOCTOU between the hash and use doesn't matter for safety: the patched tool runs the inlined configfile, never the installed script, so a later change to the script only leaves cached state stale, and the caches watch for that. The index schema hash is unchanged, and the API change is additive. `ENGINE_VERSION` needs no bump: unguarded digests are unchanged, and guarded files failed to load before. Nothing in the review is security-sensitive.

<details><summary>Full review (abridged from the reviewer's report)</summary>

### Should-fix

1. **The PrivateAttr breaks equality.** Pydantic v2's `__eq__` compares `__pydantic_private__`, so a fresh `ToolIndexEntry` whose `patch` had watched paths never equalled the stored one. `ToolIndex.holds` (`source_store/index.py:322`, used by `populator.py:1056`) then always rewrote the index, and broadcast a reload, for guarded tools. Fix: move the paths off the model, or override `__eq__`.
2. **The byte pre-check can miss a guard.** `b"script_sha256" in data` misses a double-quoted escaped key and a UTF-16 file, and both parse to the field. Then no cache layer sees the guard, although apply still checks it. Fix: in `_parse`, refuse a file whose parsed guard isn't in its bytes.
3. **Cross-branch: the chain engine.** On `tool_security_tooling`, the chain engine's review cache key calls `digest_for(key, changeset)` with no tool directory. Two revisions with identical XML and different scripts would share a cached review. Fix: pass the revision's tool directory. Suggestion: make `tool_dir` keyword-only.

### Nits

4. **A race between the hash and the ToolCache insert.** The ToolCache took the script's stat signature when it inserted the tool, after the engine had hashed the script. Fix: carry the `fstat` of the hashed file.
5. **A weak signature.** `(mtime_ns, size, ino)` misses an in-place rewrite that keeps the size and restores the mtime. Fix: add `st_ctime_ns` and `st_dev`.
6. **Inconsistent details.** A directory gave "can't read", a FIFO "is not a regular file", and device nodes were opened before the type check. Fix: stat first, and compare the inodes after opening. realpath followed by open isn't atomic, which is acceptable: anyone who can swap path components in the tool directory can rewrite the tool XML.
7. **Galaxy is stricter than the database.** Galaxy refuses `.`, backslashes, NUL and symlink escapes, while the checker's lint and guard accept them. Follow-up in the database repository: tighten its lint and guard, and update the stale L-script note in `docs/limitations.md`.
8. **A brittle fixture.** The fixture's guard pins the tool XML's sha256. Fix: add an assertion that explains a failure.
9. **Test gaps.** An override whose guard fails and falls back; the load-first order and the changed-after-hash order; a missing script that reappears in the ToolCache.
10. **The log commit.** The mismatch log test pins existing behaviour, so it could go in the baseline commit. Question: should the warning level follow the advisory's level?

### Checked, no issue

- **Path normalisation.** It matches the checker, plus stricter extras. `commonpath` on the realpath'd root is correct. Symlinked parents and files out of the tool directory are refused. A path that resolves to the tool directory itself is a mismatch. A FIFO doesn't block, and a symlink loop gives a mismatch.
- **TOCTOU.** No window matters for safety, because the installed script is never run by the patched tool.
- **States and digest.** They agree within one apply. The populator's fast path recomputes the digest independently.
- **API.** The change is additive. `INDEX_SCHEMA_HASH` is unchanged, and the private attribute stayed out of `model_dump`.
- **Data.** The 4 real database guard files validate.
- **Commit messages.** Plain Galaxy style.

### Tests the reviewer ran

- At head: 388 passed and 2 xpassed, across `test_tool_patches.py`, `test_populate_store.py` and `test_toolbox.py`.
- Baseline tree (`git archive` at `2f850c8077a`): 233 passed in `test_tool_patches.py`, including the refusal test and the INFO-level advisory test.

</details>
