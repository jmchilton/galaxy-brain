# Test challenges

Run via Opus at medium effort.

No test was changed. The branch adds three tool tests and one API test, and no unit or browser tests.

| Challenge | Answer |
|---|---|
| Right kind of test? | Yes. Tool tests run Cut as users do. The last character needs an API test, because a tool test's upload adds the missing line break. |
| Do they test the implementation? | No. They check the output and the job's message, which users see. |
| Is any test unneeded? | No. There is one for each choice of the setting, and each would fail with either of the other two choices. |
| Does the API test use the existing helpers? | Yes: `new_dataset`, `run_tool` and `get_history_dataset_content`. |
| Does it need a browser test? | No. The client isn't changed, and the setting is an ordinary select box. |

## Do they fail without the change?

I ran the script of each commit on the tests' inputs.

| Test | Without its change | With it |
|---|---|---|
| Lines left out (baseline) | passes: 30 lines, no `#` | passes |
| Message, added to that test later | fails: nothing is printed | `Skipped 4 line(s) starting with #` |
| Keep the `#` in front | fails: 30 lines, no column names | 34 lines, with `#POS`, `REF` |
| Cut like other lines | fails: 30 lines, no column names | 34 lines, with `POS`, `#CHROM` |
| Last character (API) | fails: `50` | `500` |

## Not covered

- A space after the `#` (`# name`), and a comment that contains the delimiter. The help describes the second. Both are small variants of the tested case.
- The entry for safe updates. It is one line of data, and a browser test already covers how such entries work, with another tool.

The tool and API tests weren't run again, because nothing changed. The log of the earlier run has all five tool tests of `Cut1` and the API test passing.
