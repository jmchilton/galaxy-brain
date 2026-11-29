# Review: skip `patches/_lost_and_found` in the tool patch walk

**Acted on (implementer, 2026-11-29):** item 4. The test now includes `_lost_and_found/repo_a/patch_probe/1.0.yml`, which sits at a shed key's depth below the area. The 5-segment key assertion, which could never match, is replaced by one for the key the old walk would have built, `("_lost_and_found", "repo_a", "patch_probe", "1.0")`.
- Checked against the old `collection.py`: the old walk registered that file under a `_lost_and_found` owner key, and the new walk registers nothing.
- The real area only uses `<tool_id>/<version>.yml`, which the old walk refused at the wrong depth. The fix therefore also closes a latent load path, and the commit message says so.
- The fix was folded into the change commit, now `49a530d185d` (was `f6a5de81654`). The baseline commit `e875c517a89` is unchanged.

**Not acted on:**
- **Item 5 nit (`_local` has no matching debug line).** The skipped area is the only branch that loads nothing. A debug line explains why a directory went quiet, so it stays.

The review found no other problems. The skip is an exact name match (`==`, case-sensitive). The only code that walks the collection directory is `PatchCollection._walk`. Everything else reads `paths()` or goes through the database. That includes the digest, the admin patch-file view on `tool_security_tooling` (which needs `path in c.paths()` plus a matched tool), the security report and the directory review. So nothing else can reach the area. Nothing in the review is security-sensitive.

<details><summary>Full review (abridged from the reviewer's report)</summary>

Verdict: correct and ready, with one should-fix in the test. All 286 tests in `test_tool_patches.py` pass.

1. [ok] `collection.py:209`. The skip is `==` on `"_lost_and_found"`, matched the same way as `_local`. It is not a prefix match and is not case-insensitive. Edge cases:
   - A directory symlink with that name is refused ("directory symlinks are not followed"), as `_local` would be.
   - A plain file named `_lost_and_found` has no `.yml` suffix, so it is ignored.
   - `_lost_and_found.yml` is refused as a patch file at the wrong depth.
   - Shed owners can't start with `_`, so no real owner can collide with the name.
2. [ok] Nothing else reads the tree:
   - `_walk` is the only code that lists directories. Readers use `_resolved` or `paths()`.
   - The tooling `patch_file` needs `path in c.paths()` and a matched tool before `_file_view` opens a file.
   - `security_report.py` uses only `collections_summary()`.
   - `security/directory.py` goes through `load_tool_patch_database`.
   - The guard reads in `database.py` resolve against the tool directory.
3. [ok] The digest iterates `paths()`. Only `_register` fills `_resolved`, and the skipped branch never reaches it.
4. [should-fix] The fixtures were all layouts the old walk refused, so only the log assertion told old from new. Fix: add a shed-depth file under the area and assert that its key is absent. Drop the impossible 5-tuple assertion.
5. [ok/nit] The constant and its comment sit beside `LOCAL`. The debug line matches `_refuse`'s format. Nit: `_local` has no equivalent debug line.

</details>
