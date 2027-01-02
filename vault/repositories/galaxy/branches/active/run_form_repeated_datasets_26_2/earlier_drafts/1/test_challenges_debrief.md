# Test challenges

Run via opus. The tests were sound, but some did the same work twice. One fixup commit on the fix commit removes about 20 lines. The browser tests it changes still have to run.

## Changed

- **Vitest test in `FormData.test.ts`: dropped.** It checked that an input stays empty, also when a newer dataset arrives. The browser test for the simple form now covers both: it opens the form in an empty history, then uploads the datasets.
- **Rerun test: merged into the simple form test.** On its own it also passed without the fix, so it proved nothing about it. Now the simple form test clicks the rerun button after its run and checks that all three inputs have their datasets back. This saves one test with two workflow runs.
- **Landing test: the history now has a fasta file too.** Before, `genome` had nothing to choose from, so **Run** was closed for that reason alone. Now only `counts` is missing.
- **No new helper for the datasets.** `workflow_run_setup_inputs` in `RunsWorkflows` already does this. The three browser tests share `WORKFLOW_TWO_TABLES_AND_GENOME_TEST_DATA`.
- **A comment in the custom report test** said that two inputs start on the same dataset. That is no longer true, so it was reworded.

## Kept

- **Four API tests.** Each covers its own case: the newest match, the same dataset, a converted dataset, and the same collection. They use the populators and one small helper.
- **Expanded form test.** That form has its own check before a run and its own way to submit.

## Without the fix

From reading the code, not from a run:

- The baseline API test passes.
- The other three API tests fail on the first input that should be empty.
- The simple form and landing tests fail because an input is filled. The expanded form test fails because no error appears.

## Gaps

- No test reruns a workflow that had the same dataset in two inputs on purpose. The form fills each input on its own, so this isn't a separate case in the code.

## Checked

Black, isort, ruff and prettier are clean. The 86 remaining `FormData` tests pass.
