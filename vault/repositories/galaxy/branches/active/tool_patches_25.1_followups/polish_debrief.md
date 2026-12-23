Run via Claude Opus 5.6.

# Polish debrief: tool_patches_25.1_followups

**Top-line:** ready for final review at `45fa8866f80`. Four commits were added on top of `3c42d86f52c`: one small refactor with no behavior change, one admin page correction, and two test commits. Fork CI on the new head was still running at hand-off.

```
created .../differential-review/snapshots/20261223T151547Z-polishing-45fa8866f80b.json
  polishing @ 45fa8866f80b vs origin/release_25.1 (merge-base 95e04ba7418a)
  first snapshot: 14 commits, 10 files, 52 hunks
```

"First snapshot" because the branch had no record before this pass, so it can't show what changed since John last read it. The commits since `3c42d86f52c` are:

- `e45e19402aa` shares the warn-once logic in `checks.py` (Codex).
- `3fba9a2ab59` corrects two statements on the admin page (Codex). The page is now 1,238 words.
- `a14520f5387` drops a test comment about the old behavior (checklist).
- `45fa8866f80` adds an integration test and fixture for a patch file with an unreadable check (strengthening round).

`tool_patches_api_25.1` merges from this branch and doesn't have these commits. Its tests reset `_unevaluable` and `_unreadable` in `checks.py`, which are now one set, `_warned`.

## Checks

- **Hardening:** only the [Codex review](codex_review.md) ran. The test challenges, thermo-nuclear review, baseline refactor and scope evaluation were skipped by John's decision on 2026-12-23.
- **CI at `290f8b79d1c`,** the last code commit before this pass: one failure, unrelated. Selenium `test_conditional_subworkflow_step` timed out on a tooltip in the workflow editor. The same failure appears in three other branches' runs since October. The red was not rerun.
- **CI at `45fa8866f80`:** running at hand-off.
- **Unit tests:** `test_tool_patches.py` and `test_tool_patch_config.py`, 1317 passed, 9 skipped.
- **Integration tests:** `test/integration/test_tool_patches.py`, 14 passed. The base code rejects the new test's fixture file.
- **Lint:** isort, black, ruff, flake8 and mypy are clean on the changed Python files. `make format` wasn't run, because it covers the whole tree.

## Checklist and strengthening

- Fresh subagents ran both. The checklist failed one item, the comment above, and passes all six after the fix. One of its notes, that a baseline commit message overstates its test, was wrong and was removed.
- The strengthening round corrected four claims in the description. The main one was "all or nothing", which holds for each kind of change and not for a whole mixed file. It also asked for the integration test and two highlighted sentences.

## Open questions for John

- Should an unreadable check show in the API when its file isn't the one supplying the tool's patch, or doesn't load? It is only logged now. See the [Codex review](codex_review.md).
- Should [tool-patches#2](https://github.com/galaxyproject/tool-patches/pull/2) merge first? The published format page still cites Galaxy's admin page for detail that this branch trims.
