# Test challenges

Run via Claude Opus 5.6 at low effort.

Two tests for the new alert repeated what the browser tests check, so they are gone. No test was missing. All unit and client tests pass.

This covers the whole branch, but mostly the two newest commits. The older tests were [challenged before](../1/test_challenges_debrief.md), and nothing there needed to change.

## Changes

All are in one fixup of "Say which columns of an import sheet Galaxy ignores".

- **Dropped, sample sheets:** the unit test that a sheet's ignored columns are reported. The browser test uploads such a sheet and reads their names in the alert.
- **Dropped, client:** the check that the ignored names are picked out of the server's answer. Both browser tests do this with a real answer.
- **Changed:** the two other unit tests for ignored columns now check the data that the client gets. Before, they imported a class that is new in this branch. On older code, their whole files failed at that import, and not at the check.
- **Renamed:** `test_parse_reports_ignored_columns` now ends in `_except_blank_ones`. That is the part that only this test covers.

## Kept

| Test | Why |
| --- | --- |
| Columns without a header aren't reported | No browser test has such a sheet |
| Extra columns are ignored for an existing collection | No browser test covers this |
| Pairs without names, and collection types Galaxy can't import (4 cases) | They check the advice in each error. The other errors of this parser are tested in the same way |
| The alert in the sample sheet grid can be dismissed, and comes back for another sheet | No browser test dismisses it or uploads a second sheet |

## The alert in the rule-based import

A reviewer noted that only a browser test covers the alert in `BuildFileSetWizard.vue`. I left it so. That test uploads a real sheet and reads the alert, and a client test would repeat it with a made-up answer. Dismissing is part of the alert itself, which the grid's test covers.

## Results

| Tests | Result |
| --- | --- |
| Python: both parsers, the list of headers, examples in the code | 162 pass |
| Client: `Collections` | 131 pass |
| Browser tests | not run again, as they didn't change |

**Do the tests find mistakes?** I made 16 small mistakes in the new code, one at a time: 12 in the parsers, and 4 in the alert and the grid. The remaining tests found all 16.

**Without the change:**

- The baseline cases pass with the old rule, in Python and TypeScript.
- The 6 cases for the two newest commits fail on the commit before them.
- On `release_26.2` these fail too, and so does the test that an extra column can't replace a workflow's own.
- I didn't run the client test of the grid or the browser tests on older code. They would fail because there is no alert.
