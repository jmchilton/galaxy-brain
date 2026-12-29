Run via Claude Opus 5.6.

# Polish debrief: tool_patches_block_unreadable_25_1

**Top-line:** ready for final review at `f5be6effea3`. Three commits were added after John's review at `e99a6ab5957`. Two close ways an old copy of a blocked tool could still run, or a broken patch file could be missed. The third only extends a test. Fork CI on the new head was queued at hand-off.

```
created .../differential-review/snapshots/20261223T165731Z-polishing-910351734100.json
  polishing @ 910351734100 vs origin/release_25.1 (merge-base b3aba3e17aab)
  since 20261223T163708Z-implementation-e99a6ab5957a:
    commits: 3 same, 0 rebased, 0 changed, 2 new, 0 dropped
    hunks:   55 carried, 14 changed, 20 new, 4 dropped
    new     316d42583904 Drop every loaded copy of a tool Galaxy refuses for its patch file
    new     910351734100 Also drop a refused tool's data manager and converter copies

created .../differential-review/snapshots/20261223T170244Z-polishing-f5be6effea3c.json
  polishing @ f5be6effea3c vs origin/release_25.1 (merge-base b3aba3e17aab)
  since 20261223T165731Z-polishing-910351734100:
    commits: 5 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   87 carried, 1 changed, 1 new, 1 dropped
    new     f5be6effea3c Test that a real toolbox reload drops a refused tool's copies
```

Against John's marks, 55 hunks are still reviewed, 14 changed and 20 are new.

- `316d4258390` fixes the [Codex](codex_review.md) findings.
- `91035173410` fixes what the strengthening round and the checklist found: data manager and converter copies that survived a toolbox reload, a removed `compat` file that blocked its tool, an error that didn't say what to do, and a stack trace for blocked data managers.
- `f5be6effea3` runs the reload test through Galaxy's own reload function, after the checklist found that call untested.

## Checks

- **Hardening:** of the hardening steps, only the Codex review ran. The test challenges, thermo-nuclear review, baseline refactor and scope evaluation were skipped, as for `tool_patches_25.1_followups`.
- **CI:** no job has failed on any of the branch's commits. Each push cancelled the runs before it, so most of the suite hasn't finished on any commit yet.
- **Unit tests at `91035173410`:** `test_tool_patches.py` 1,236 passed, 9 skipped; toolbox, tool panel manager and patch config tests 59 passed; `test/unit/config` 67 passed; `test/unit/data/datatypes` 234 passed.
- **After `f5be6effea3`,** which changes only `test_toolbox.py`: that file, 44 passed.
- **Integration tests at `91035173410`:** `test/integration/test_tool_patches.py`, 15 passed.
- **Lint:** isort and black are clean on the whole tree; ruff, flake8 and mypy are clean on the changed files.

## Strengthening round

One round. It corrected the claims that every old copy is dropped, that the error says what to do, and that only possible security files block, by fixing the code. In the description it added the missing compatibility risk (a correct use of a new op or check type takes that tool offline on older servers) and the reason Galaxy doesn't apply just the readable part of a file.

## Open questions for John

- When Galaxy can't read which changeset of a repository is installed, a tool with only override files loads unpatched, with a warning. Should it be blocked?
- A request for a blocked version can run another installed version, Galaxy's usual fallback for a missing one. Is that right for a blocked version?
- `galaxyproject/tool-patches` `main` still documents and lints for the opposite behaviour. It needs its own PR before or alongside this one.

## After the PR opened

John decided the first open question: a broken `compat` file that keeps a later collection's security patch off a tool now blocks it (`5b4ca783360`). `0c33943fc20` clears the registry's cached converter lookups, a gap found while writing the merge-forward directions, and `814b4f58bc2` fixes a type error that failed CI.

```
created .../differential-review/snapshots/20261223T182200Z-revision-5b4ca7833604.json
  revision @ 5b4ca7833604 vs origin/release_25.1 (merge-base b3aba3e17aab)
  since 20261223T170244Z-polishing-f5be6effea3c:
    commits: 6 same, 0 rebased, 0 changed, 3 new, 0 dropped
    hunks:   74 carried, 12 changed, 7 new, 3 dropped
    new     814b4f58bc22 Fix a type error in the toolbox reload test
    new     0c33943fc20d Forget cached converter lookups when dropping a refused converter
    new     5b4ca7833604 Refuse a tool when an unreadable file keeps a security patch off it
```
