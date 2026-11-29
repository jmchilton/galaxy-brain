# Review: tool patch files with no upstream entry (2026-11-29)

The normal review of `b6a48a8a51f` found no bugs. I acted on the commit message finding and on three of the four nits; the amended commit is `de180fee4e0`. The change itself is the same as the reviewed one: the amend changes only comments, one test assertion and the commit message.

- **Commit message.** It no longer presents "no digest changes" as reassurance. It now says that files refused only because of the rule load with the same bytes and so the same digest, and why `ENGINE_VERSION` is not bumped.
- **`ENGINE_VERSION` comment** (`database.py`). It now says the bump policy applies from the first release, so this precedent is written down.
- **Rescue test.** `test_deprecated_flags_dont_rescue_invalid_files` now asserts that each file gives the same errors (type, location and message) with the flags as without them. A bare `raises` would also have passed if the flags were refused as extra keys.
- **The `model_fields` check.** It had been repeated in all 16 accept cases; it is now one standalone test.
- **The `upstream` comment** (`model.py`). It now also names advisories for findings that no upstream change fixes.
- **Removal note.** The `DEPRECATED_FLAGS` comment now says the flags may be refused only once collections have stopped writing them, because a file that carries a refused key is skipped whole.

Not acted on:
- **Not bumping `ENGINE_VERSION`.** The reviewer recommended against bumping, and I followed that. The feature is unreleased, the earlier widening commits did not bump either, and the collection's lint already refused every file this change newly accepts.
- **A deprecation log when a flag is dropped.** Galaxy parses each file once per process, so a log would fire once for every flagged file. That is about the whole collection until it strips the flags, which is noise. The comment records the removal condition instead.
- **The collection's docs and lint still describe the flags.** That is outside Galaxy; the collection's owner updates them.

## Details

The reviewer's report, condensed:

1. **Nothing that should be refused gets through.** A scratch script confirmed each of these is still refused, each on its own rule:
   - an advisory with no `fixed_in` or an empty one;
   - a file with neither ops nor an advisory;
   - malformed upstream entries;
   - an op, upstream entry or advisory without `kind` in a mixed file;
   - an advisory-only file that carries an ops field;
   - unknown codes;
   - misspelled keys, through `extra="forbid"`.

   The only other reader of `upstream` is `database.py` `_unit_fields`, which handles an empty list. Nothing else reads upstream or relies on the rule.

   One shape is newly accepted: a single-kind security file whose only upstream entry is of another kind. The collection's format allows that.
2. **The flags are inert.**
   - Nothing in `lib/`, `client/src`, `doc/` or the config schemas reads them.
   - The before-mode validator runs ahead of the `extra="forbid"` check, and input that isn't a dict passes through to the usual `model_type` error.
   - The flags never enter `model_fields_set`, and the JSON schema still has `additionalProperties: false`.
   - Dropping them at any value is right, because keeping "written only when true" would keep rules for a field that is going away.
   - The collection's own tooling reads raw YAML, not `PatchFile`, so this change can't break it.
3. **Cache.**
   - The stale-store risk is real in theory. A refused file still feeds its bytes into the digest, so a store populated by the older code would pass `indexed_patch_is_current` and keep serving the unpatched source.
   - In practice no lint-clean collection has such files, and the collection's flag-stripping commit changes the bytes, and so the digests, of every flagged file.
   - The reviewer recommended not bumping `ENGINE_VERSION`.
   - `INDEX_SCHEMA_HASH` is unaffected, because `ToolIndex` doesn't embed `PatchFile`.
4. **Tests.** Everything `d74349dea90` and `fb2a48ed604` pinned is still covered, inverted where the rule is gone. The accept test is not vacuous: without the validator, `extra="forbid"` makes it fail.

   The findings: one should-fix (the commit message) and four nits (the rescue test's assertion, the repeated `model_fields` check, the `upstream` comment, the `ENGINE_VERSION` comment). There was also one question, about how the flags get removed.
5. **Unit tests.** 290 passed at `b6a48a8a51f`; ruff, black and mypy are clean on the changed files. There were no security findings and no private report.
