# PR #25131 initial review (default profile)

- Profile: default (`_shared/reviewers/default.md`)
- Model: Claude Opus 5.5, effort: low
- Reviewed commit: `9f8b46e0478bb2015cec6c85023b3e7dab4d7205` (3 commits on `origin/dev`)

## Verdict

Approve with changes. The code is correct and the tests cover each filter type for the three states: table missing, table missing with `add_value`, and table configured after the tool loads. The main problem is that the PR description no longer describes the code. The last two commits defer named-column resolution in every `Filter` subclass, so a tool whose data table is missing now loads, and its column filters become no-ops. The description says nothing about this and still describes a three-case error that the code doesn't raise. One design point: the deferral guard is copied into nine `filter_options` methods, when one skip in `DynamicOptions.get_options` would cover them all.

Ran `test/unit/app/tools/test_data_table_select_options.py`, `test_dynamic_options.py`, `test_parameter_validation.py` and `test_select_parameters.py`: 84 passed. `test_dynamic_option_cache` failed on a `from_url` fetch, which needs the network and is unrelated to this PR.

## Findings

### P2 1: PR description doesn't match the code

The description says `column_spec_to_index` "distinguishes the three cases: data table not configured, table configured but column unknown ..., and a non-table option source with an undefined column name". `_invalid_column_spec_message` has two branches: column not in the table (`columns_from_table`), and neither a `<column>` name nor an integer. The not-configured case never reaches `column_spec_to_index`. Instead:

- `86565b816f5` / `9f8b46e0478` add `Filter._parse_column` / `_column_index`, so a named column on a missing table is kept as a string. Every column filter (static_value, regexp, param_value, unique_value, multiple_splitter, attribute_value_splitter, sort_by, data_table, data_meta) then returns its input unchanged. Tools that used to fail to load now load, with only the `add_value` rows showing.
- `DynamicOptions.__init__` now parses declared `<column>` elements when the table is missing, which it didn't do before.
- The per-access warning in `missing_tool_data_table_name` has moved to a single warning at load time.

The paragraph "Numeric column indices keep working regardless of server configuration, so tools can opt into robust loading by using them" is out of date too: named columns now load as well.

Fix: rewrite the description to cover the deferral and the no-op filters, and name the extension of `03f40d1a00d` (the data_meta-only deferral from #24798) to every filter type. List the two error messages the code actually raises, and drop the "opt into robust loading" paragraph.

### P2 2: Deferral guard copied into nine filters instead of handled once

Each column filter now starts with the same lines:

```python
column = self._column_index(self.column)
if column is None:
    return list(options)
```

There are also three helpers on `Filter` (`_parse_column`, `_column_index`, `_column_indices`). `_column_index` returns `None` only when the table is missing, and then `get_options` takes its `else:` branch (no `file_fields`, `tool_data_table`, `dataset_ref_name` or `missing_index_file`). That is the loop at `dynamic_options.py:1098`, the only place the guard can ever fire. In `get_fields` the table exists, so every spec resolves.

Suggested shape: record the parsed column specs on the base `Filter`, for example `self._column_specs`, filled by `_parse_column`, and add a predicate like `Filter.columns_unresolved` (true when a spec is still a `str` and `dynamic_option.tool_data_table is None`). Skip those filters in the one `get_options` loop. Each `filter_options` then resolves through a single `_column_index(...) -> int` with no `None` branch, and `_column_indices` and the `cast` go away. Future filter types also don't have to remember the guard. Behaviour stays the same, because only filters that keep or change existing rows are skipped, and `add_value` still runs.

A related point: when a table is configured after the tool loads but lacks the named column, the `ValueError` now comes at request time, from `filter_options` in `get_fields`, not at tool load. The new message is clear, so this is acceptable, but the description should mention it.

### P3 1: Load-time warning says options "stay empty"

The warning reads "its options stay empty until the table is configured". With an `add_value` filter, which is the case `9f8b46e0478` handles, they aren't empty. Suggest "its data-table options are unavailable until the table is configured".

### P3 2: Late-install test only checks that some options come back

`test_filter_on_a_table_installed_after_loading` asserts `param.get_options(...)` is truthy. That passes whether the filter runs correctly or not at all. For example, a static_value filter that never ran would still return all 4 rows. Stronger: build the same filter against the configured `refs` table and assert both parameters return equal options. That shows a filter resolved late behaves the same as one resolved at load.

## Notes (not findings)

- `DynamicOptions.__init__` raises `AttributeError` when `tool_param.tool is None` with `from_data_table` (it reads `tool.name` for the warning). On `origin/dev`, `parse_xml_validators(self.tool_param.tool.app, ...)` in `__init__` already fails the same way, so this isn't a regression.
- An `add_value` row on a table-backed select without `<column>` elements has `largest_index + 1 == 1` fields. A later column filter, once the table is configured, would raise `IndexError` on it. This problem exists already and the PR doesn't touch it.
