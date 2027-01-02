# Test challenges

Run via Opus at medium effort.

No test was changed. The branch adds one tool test and no unit, API or browser tests.

| Challenge | Answer |
|---|---|
| Right kind of test? | Yes. It runs the tool as users do and checks the output and the job's message. A unit test would add nothing. |
| Does it test the implementation? | No. Both checks are on what a user sees. |
| Is any check unneeded? | No. The line count shows that no other line is lost, the check for `#` shows that the right lines are left out, and the `chr1`, `500` line shows that the columns are cut. |
| Does the baseline test pass alone? | Yes. The script at `dev` and at the baseline commit gives 30 lines, none with `#`, and the expected line once. |
| Does the message check fail without the change? | Yes, at its own assertion: the old script prints nothing on stdout. The new one prints `Skipped 4 line(s) starting with #`. |
| Does it need a browser test? | No. The branch doesn't change the client, and the expanded dataset already shows a job's stdout. |

**Not covered:** no test checks that the message is absent when nothing was skipped. Running the script on `1.bed` shows that it is. A test for it would also pass without the change, so it wasn't added.

These checks ran the Perl script from each commit directly. The tool tests weren't run again, because nothing changed. The log of the earlier run has all 3 tests of `Cut1` passing.
