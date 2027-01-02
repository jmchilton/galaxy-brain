# Polish debrief

Ready for John's final review, at `584ffb44874`. Polishing added one unit test and changed no other code.

## Questions for John

None is answered yet. The description follows the recommended answers.

1. **Should all inputs that would repeat a dataset stay empty, not only the second?** I recommend yes. The form can't know which one the dataset is for.
2. **Should one input keep the dataset if all the others would have to convert it or map over it?** I recommend yes. Without this, a new FASTA file would also empty the genome input, because Galaxy can convert FASTA to a table. Reviewers will probably ask about this, so the description explains it below the table.
3. **Is it fine that users choose twice when the same dataset is right for both?** I recommend yes. One IWC workflow asks for this.
4. **Is `release_26.2` the right base?** I recommend yes. The bug is in 25.1 too, but #25255, which this builds on, is only in 26.2.
5. **Should tool forms do the same?** I recommend no.
6. **Should `enable_unique_workflow_defaults` be removed?** I recommend yes, separately on `dev`. It has done nothing since 2016.
7. **Should the chosen dataset that gets replaced while the form is open have its own issue?** I recommend yes, soon. It happens if the dataset isn't among the first 50 and the history changes. The description doesn't mention it.

## When the PR is opened

- **Issue number:** the [issue](../../../issues_incubator/incubating/run_form_same_dataset_several_inputs/index.md) isn't filed. If it is, start the description with "Fix 🎯 #number".
- **Pictures:** the description uses `before_simple.png` and `workflow_run_repeated_dataset_simple.png` from `screenshots/`. They aren't in Git and have to be hosted first.

## What was done

- **Checklist:** all nine items pass, in [pr_checklist.md](pr_checklist.md). It was checked again after the new test.
- **New unit test:** a required data input stays empty if it must not start on its first option, also after new options arrive. Until now only the browser tests covered this. It fails without the setting.
- **Description:** the strengthening round corrected the merge advice and made the first sentence more exact. It also added why the form doesn't try the next dataset.
- **Merging:** tried again with `dev`. With the new test, `FormData.test.ts` conflicts as well. Keeping both sides isn't enough in four of the five files, other than the [implementation debrief](implementation_debrief.md#merging) said. I corrected it there.

## Checks

| | Result |
| --- | --- |
| Browser tests of the run form, rerun and landing | 31 pass and 1 is skipped, with Playwright and the strict check CI uses. These are both other files in full, and 26 of the 43 tests in `test_workflow_run.py`, those with dataset inputs or uploads. The skipped one needs a local test server |
| Vitest, `FormData.test.ts` | 87 pass |
| Formatting and lint of the changed files | prettier, ESLint, black, isort and ruff pass |
| Mypy | 5 errors, in `managers/notification.py` and `selenium/driver_factory.py`. The branch changes neither |
| CI on the fork | Nothing has failed. The performance tests and the unit tests with Postgres pass, the rest is running or queued. Workflows that the new test doesn't concern keep running at `589f02d874a`. The Pulsar package and CWL runs, which looked failed before, are switched off in Galaxy |

Not run again, as no such code changed: API tests, `vue-tsc`, Selenium, and `make format` on the whole repository.

## Snapshot

```
created vault/repositories/galaxy/branches/active/run_form_repeated_datasets_26_2/differential-review/snapshots/20270102T034231Z-polishing-584ffb44874f.json
  polishing @ 584ffb44874f vs origin/release_26.2 (merge-base 6452a70cad88)
  since 20270102T032439Z-hardening-589f02d874a8:
    commits: 4 same, 0 rebased, 0 changed, 1 new, 0 dropped
    hunks:   36 carried, 0 changed, 1 new, 0 dropped
    new     584ffb44874f Test that a data input can start empty although it has options
```
