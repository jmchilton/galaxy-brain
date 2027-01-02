# Polish E2E tests

The three browser tests now wait until an input shows that nothing is chosen, and can no longer start choosing before the form offers all three datasets.

Run via opus. One fixup commit on the fix commit. The three tests have not run since these edits.

## Changed

- **New target `workflow_run.input.no_selected_value`.** It matches the "Select a ..." text of an input that has options but no choice. The tests wait for it. Before, they checked once that no choice was there, which also passes if the input is missing.
- **The genome is now uploaded last.** The simple form test opens the form first and then uploads. The genome was the second of three files, so the form could show it before it offered the third, `results.tabular`. Choosing that one could then fail. Now a form that shows the genome offers both tables too. The numbers are now `1: counts.tabular`, `2: results.tabular`, `3: genome.fasta`.
- **Shared check `_assert_only_genome_selected`.** The simple and expanded form tests both use it. The expanded test now checks that both tables are empty before it clicks **Run**. Before, it only saw the error on `results`.

## Nothing to change

- No CSS selectors and no sleeps in the new tests.
- Each test takes screenshots.
- The DOM needs no new attributes, and the client needs no refactoring.
- `client/src/utils/navigation/schema.ts` still has the old name `validation_error`. That file is generated and was already out of date, so it was left alone.

## Checked

Black, isort, ruff and prettier are clean. The new selector resolves as intended. Everything used works in both Playwright and Selenium according to the code.

## To run

- `test_workflow_run.py`: `test_inputs_repeating_a_dataset_start_empty_simple_form` and `test_inputs_repeating_a_dataset_start_empty_expanded_form`
- `test_workflow_landing.py`: `test_dataset_in_request_is_not_repeated`
