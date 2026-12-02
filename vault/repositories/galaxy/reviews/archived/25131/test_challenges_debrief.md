# Test challenges debrief — PR #25131

Profile: gx_test_challenger · Claude Opus 5.5 · effort low · reviewed `9f8b46e0478bb2015cec6c85023b3e7dab4d7205`

Tests run in the PR worktree with a sibling worktree's venv (`pr/24745/.venv`, `PYTHONPATH=lib`); the PR worktree has no `.venv`. No changes left behind.

## What the PR adds (all in `test/unit/app/tools/test_data_table_select_options.py`)

`MISSING_TABLE_FILTERS` (9 filter XMLs, covering 8 filter types plus an integer `sort_by`) parametrizes three tests:

| Test | Red at `origin/dev` lib? | Assertion strength |
|---|---|---|
| `test_filter_on_a_table_that_is_not_installed_still_loads` | yes (8/9; `sort_by column="2"` passes) | `== []`: true for any filter behavior once loading succeeds |
| `test_filter_on_a_table_installed_after_loading` | yes (8/9) | truthy only: **passes when the deferred column is never resolved** (see mutant) |
| `test_filter_after_added_value_on_a_table_that_is_not_installed` | yes (9/9) | exact: the add_value row passes through |

Single tests: `..._data_meta_..._with_a_dataset` (red at base; asserts `== []`), `test_unknown_declared_column_on_a_table_that_is_not_installed`, `test_unknown_table_column`, `test_table_that_is_not_installed_logs_warning` (all red at base, exact messages).

Base run: 29 failed / 19 passed. PR head: 48 passed.

## Mutation check: late table configuration

Mutant: `Filter._column_index` returns `None` for any str column (never resolves once the table appears, so every filter passes all rows through forever). Result: **all 48 tests pass.** `test_filter_on_a_table_installed_after_loading` asserts only `param.get_options(...)` is non-empty, which unfiltered rows satisfy. So the "table configured later" path, the point of storing the spec instead of an index, has no test that would catch a filter silently staying disabled.

Fix: give each case its expected result against the fixture's 4 rows (e.g. static_value `version=5.0` → 3 rows; regexp `5` → 3; param_value `other=5.0` → 3; unique_value on version → 2; sort_by version → `Human old` first; data_table filter → 4; splitters → their split counts). Parametrize as `(filter_xml, expected)` pairs, or compare against the same filter built on the already-configured `refs` table, which needs no hand-written expectations:

```python
late, trans = table_select(f'<options from_data_table="refs_late">{filter_xml}</options>')
...configure refs_late...
eager, _ = table_select(f'<options from_data_table="refs">{filter_xml}</options>')
assert late.get_options(trans, values) == eager.get_options(trans, values)
```

The comparison only works if the two disagree for some fixture row, so pair it with one sanity check that the filter changes the row count (e.g. static_value → 3, not 4).

## Redundant tests

- `test_filter_on_a_table_that_is_not_installed_still_loads` is covered by `test_filter_after_added_value_...`: same parametrization, also builds the param (so also proves loading), and asserts something a broken filter could fail. Drop it, or merge the two by giving the add_value case its own parameter.
- `test_data_meta_filter_on_a_table_that_is_not_installed_still_loads` (pre-existing) and the new `..._with_a_dataset` both assert `== []` on a missing table. The new one is red at base (crashes at filter time), so it earns its place, but adding an `add_value` row would let it assert the pass-through like the other filters do. Consider adding data_meta to the add_value parametrization (needs the `reads` value) and dropping the duplicate.

## Untested sibling path: declared `<column>` + missing table

With `<column>` elements and a missing table, columns resolve at load (`columns_from_table` is False), so filters run with real indexes on add_value rows instead of passing them through. Probe (not committed):

- declared value/name/version columns, `add_value value="none"`, `static_value column="version" value="5.0"` on `refs_missing` → `[]` (add_value row dropped).
- Same with `sort_by`/`unique_value` → `[("none", "none")]`.
- Same with the from-table spec (PR's parametrized test) → `[("none", "none")]` for static_value.

So add_value rows survive a static_value filter only when columns come from the table. Only the error branch of the declared-column path is tested (`test_unknown_declared_column_...`). Either pin the declared behavior with a test or make it consistent; the author should decide which behavior is intended. The declared + late path works (probe: 3 rows after configuring the table) but is also untested.

## Layer

Unit tests are the right layer for filter semantics. The user-visible regression, though, is "a tool referencing an unconfigured data table with a named-column filter fails to load" (toolbox load, tool shed metadata/validation via `tool_validator.py`). Every new test builds a bare `SelectToolParameter` against `Bunch(app, profile, name)`. One tool-level test through `create_tool_from_source` (e.g. `UsesTools._init_tool` in `lib/galaxy/app_unittest_utils/tools_support.py`, or `test_parameter_parsing.py`'s `_parameter_for` next to `test_select_options_from`) loading an XML tool with `<options from_data_table="missing"><filter type="static_value" column="version" .../></options>` and asserting the tool loads and `tool.params_with_missing_data_table_entry` lists the param would cover the real entry point. Optional.

No API/integration/E2E test needed: no UI or API surface changes.

## Mocks

`mock.Mock(spec=HistoryDatasetAssociation)` with stubbed `metadata.element_is_set`/`get` in the data_meta test is acceptable; with no table rows the dataset only has to get past `get_dependency_name`/metadata lookup. Not worth a finding.

## Test plan (recommendations)

1. Strengthen `test_filter_on_a_table_installed_after_loading` to assert filtered results (P2).
2. Drop or merge `test_filter_on_a_table_that_is_not_installed_still_loads` into the add_value test; fold data_meta into the add_value parametrization (P3).
3. Add a test pinning declared-`<column>` + missing-table behavior with add_value (P3; resolve the divergence first).
4. Optional tool-level load test via `create_tool_from_source` (P3).
