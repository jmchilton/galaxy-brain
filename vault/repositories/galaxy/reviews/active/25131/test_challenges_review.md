# Test challenges review — PR #25131

Profile: gx_test_challenger · Claude Opus 5.5 · effort low · reviewed `9f8b46e0478bb2015cec6c85023b3e7dab4d7205`

**Verdict:** Coverage is broad: every filter type is parametrized over missing-table loading and add_value pass-through, error messages are pinned, and 29 of the 48 tests fail against `origin/dev`. But the table-configured-later test doesn't check that filters apply once the table appears. A mutant that never resolves deferred columns passes the whole file. One should-fix plus small cleanups. Details and probes: [test_challenges_debrief.md](test_challenges_debrief.md).

### P2 1 — Late-configured-table test passes when filters stay disabled

`test_filter_on_a_table_installed_after_loading` asserts only that `get_options` is non-empty. With `Filter._column_index` mutated to return `None` for every str column, so filters never resolve and pass all rows through, all 48 tests still pass. The late-resolution path, the reason `_parse_column` stores the spec, has no real test.

Fix: assert each case's filtered result against the 4-row fixture (static_value/regexp/param_value → 3 rows, unique_value → 2, sort_by → order), or compare against the same filter built on the already-configured `refs` table, plus one row-count check so the comparison isn't vacuous.

### P3 1 — `..._not_installed_still_loads` duplicates the add_value test

`test_filter_on_a_table_that_is_not_installed_still_loads` uses the same parametrization as `test_filter_after_added_value_on_a_table_that_is_not_installed`, which also proves loading and asserts the pass-through. Its `== []` holds for any filter behavior once loading succeeds. Drop it. The same goes for data_meta: the new `..._with_a_dataset` test asserts `== []`. Adding data_meta (with `reads`) to the add_value parametrization would let it assert pass-through, and the pre-existing `..._data_meta_..._still_loads` could then go.

### P3 2 — Declared `<column>` + missing table: add_value behavior diverges and is untested

When `<column>` is declared, columns resolve at load and filters run on add_value rows. A probe with `add_value` plus `static_value column="version" value="5.0"` on a missing table returns `[]` with declared columns but `[("none","none")]` when columns come from the table. Only the unknown-declared-column error is tested. Decide which behavior is intended and pin it with a test, extending `MISSING_TABLE_FILTERS` cases with declared columns.

### P3 3 — Optional: one tool-level load test

All new tests build a bare `SelectToolParameter` on a `Bunch` tool. The reported failure is a tool not loading, in the toolbox or in tool shed validation. One test through `create_tool_from_source` (`UsesTools._init_tool`, or next to `test_select_options_from` in `test_parameter_parsing.py`) with a named-column filter on a missing table, asserting the tool loads and `params_with_missing_data_table_entry` lists the param, would cover the real entry point. Optional.

No E2E/API test warranted.
