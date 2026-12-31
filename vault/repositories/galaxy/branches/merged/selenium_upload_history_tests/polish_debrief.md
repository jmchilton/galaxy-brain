Run via Claude Fable 5.2.

# Polish debrief

The branch passes its checklist and has a PR description, title options and tags. One strengthening task changed code: the three `["archived"]` assertions in `test_history_archive.py` now print the history they read, each folded into its own test commit. Head is `a3177b1e4c3`, pushed to `jmchilton`. No PR was opened and nothing was posted to GitHub.

## What ran

- **CI.** Fork CI on `a3177b1e4c3` is green apart from macOS startup. Its two jobs are cancelled after about thirty minutes with no log, as they are on every fork branch that day (`issue_25617_sample_sheet_narrow_26_0`, `galaxy_ui_driver`, others), so it is unrelated and was not rerun. Playwright tests and Integration Selenium passed.
- **Selenium backend.** Pull request CI runs `lib/galaxy_test/selenium` under Playwright only; the Selenium backend runs in the weekly `selenium.yaml` job. I dispatched that job on the fork for this branch ([run](https://github.com/jmchilton/galaxy/actions/runs/52656218522)). All nine of the branch's framework tests passed. The run's two failures are `test_collection_builders.py::test_build_paired_list_swapped` and `test_history_panel.py::test_shift_click_selects_a_range`, in files the branch does not change. The three integration tests still have no Selenium run: `integration_selenium.yaml` pins Playwright.
- **Checklist.** [`pr_checklist.md`](pr_checklist.md), by a subagent on Claude Opus 5.6 at high effort: all six items pass. After the assertion change I edited its one bullet about those assertions by hand instead of rerunning it.
- **Strengthening.** One subagent round (Claude Opus 5.6, high). It returned the one code task above and a list of description corrections, all applied:
  - the opening claim said the options were "reached only through the API"; the header checkboxes have no API equivalent, and `dev` does test the POSIX default;
  - the Selenium job covers nine of the twelve tests, not all;
  - a tour in a server's own tour directory that uses a removed target stops Galaxy from starting, not just the tour from loading;
  - "failed at its own assertion" overstated the test challenge, since two tests fail at a wait or inside a helper;
  - smaller counts and wording (screenshot sleep callers, remote row ids, six splits).
- **Branch check.** `make format` changes nothing. mypy on the changed Python files reports only missing return annotations on test functions in the changed lines; Python linting is green in CI.
- **Titles and tags.** [`pr_titles.md`](pr_titles.md), [`pr_tags.md`](pr_tags.md).

## Left over

- **Question for John: keep the two removed navigation targets as aliases?** `paste_links_row_deferred_checkbox` and `_label` could stay in `navigation.yml` with their old selectors, which still match. That would remove the one real risk in the description (a site's own tour using them stops Galaxy from starting). It keeps two redundant targets. The branch leaves them removed.
- The three integration tests have not run under Selenium anywhere.
- No local browser run was made during polishing; the assertion-message change was checked by fork CI (Playwright and Selenium).

## Snapshot

```
created .../differential-review/snapshots/20261230T032910Z-polishing-a3177b1e4c35.json
  polishing @ a3177b1e4c35 vs origin/dev (merge-base bdcf3575aba4)
  since 20261230T013021Z-hardening-34860e931982:
    commits: 11 same, 6 rebased, 3 changed, 0 new, 0 dropped
    hunks:   51 carried, 1 changed, 0 new, 0 dropped
    changed c25b85dbb13a Test archiving the current history from History options (1 differing hunk)
    changed bde71ea137ca Test unarchiving a history from Archived Histories (1 differing hunk)
    changed a3177b1e4c35 Test that an archived history set as current shows the archived notice (1 differing hunk)
```
