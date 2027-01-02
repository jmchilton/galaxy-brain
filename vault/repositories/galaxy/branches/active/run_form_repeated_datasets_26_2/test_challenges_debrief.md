# Test challenges

Run via opus.

**Afterwards:** the collection case was added to the API test and passes.

**Result: keep all the tests. One addition is worth making: a converted collection in the API test.** Recommendations only; nothing was changed or run. Head `d9e8be76016`.

## Add

- **A collection that only fits after conversion.** `DataCollectionToolParameter` passes the new mark in its own line (`lib/galaxy/tools/parameters/basic.py:3507`), and no test reads it. If it were wrong, a list of fasta files would empty the input for genomes as well.
  - Extend `test_run_form_data_inputs_repeating_a_dataset_keep_only_direct_match` with two inputs: `genome_list` (`list`, fasta) and `table_list` (`list`, tabular).
  - Create the list with `create_list_in_history(history_id, contents=[">a\nAC\n"], ext="fasta")`.
  - `table_list` should be empty and `genome_list` should have no mark.

## Change only if the note is reworded

- `FormElement.test.js` looks for "the newest dataset" and "the newest collection". With the text from the [review](subagents/rescope_review.md), the note starts with "The newest", so both checks need a capital letter.

## Keep

| Test | Why |
| --- | --- |
| API: newest match | Baseline. Passes without the fix, as it should |
| API: same dataset | Several direct matches: all empty |
| API: only direct match | One direct match is kept, before and after the conversion. Two tables cover three inputs |
| API: same collection | Several direct matches, and mapping over against a direct match |
| Vitest: the note | Only this test covers the text for collections and that text inputs never show the note |
| Browser: simple form | Open form, history updates, the note comes and goes, rerun |
| Browser: expanded form | Own form, own check before the run |
| Browser: landing request | A value from a request stays, and the other input stays empty |

- **Overlap:** the first two checks of the Vitest test are also in the simple form test. They are two lines and lead to the other two, so they can stay.
- **No browser test for the kept input.** For the form it is an ordinary filled input, and the API tests cover the rule.
- **The reads in the browser tests are right.** Galaxy converts `fastqsanger` only to `fqtoc`, which isn't tabular. So the tables never start on them.

## Without the fix

From reading the code:

- The baseline test passes. The other API tests fail on an input that should be empty.
- With the original scope, the direct match test fails on `genome`, and the collection test on `reads`.
- The Vitest test fails on the missing note, and the browser tests on inputs that are filled.

## Checked

Helpers and populators are used where they exist. There are no fixed sleeps and no CSS selectors in the browser tests. The selector for the note is in `navigation.yml`.
