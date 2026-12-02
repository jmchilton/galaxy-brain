Pitched as a clearer error, but this is a load-behavior change: tools whose `from_data_table` select filters on a named column used to fail to load when the table isn't configured and now load with empty (or unfiltered `add_value`) options, which quietly changes which tools servers expose (a hard-to-reverse precedent for tool authors and admins).

<details><summary>Risk Details</summary>

- Toolbox contents change on servers missing tables (e.g. usegalaxy instances without a given `.loc`/table): tools previously absent now appear with an empty select; users can open them but not run them meaningfully.
- Filters now pass `add_value` rows through unfiltered while the table is missing, so a tool can show options its filters were meant to hide.
- Once tools with unconfigured tables load, tool authors may start relying on it; restoring a load-time failure later would remove tools from toolboxes again.
- One `log.warning` per parameter at every tool load or reload; large toolboxes with many unconfigured tables (shed tools installed without data managers) get noisy startup logs.
- Tool Shed `tool_validator.py` and `params_with_missing_data_table_entry` key off `missing_tool_data_table_name`; tools that once failed at load now reach these checks, so Shed metadata and admin "missing table" reporting may list tools they never saw before.
- Workflows and job reruns with saved values for these selects now load a tool whose options are empty; expect "value not in legal values" validation errors at run time rather than a missing-tool error.
- A `<column>`-declared parameter with a missing table now parses its columns eagerly; malformed `<column>` declarations that were never parsed before may now raise at load.
- When the table appears later (data manager run, table reload), resolution is lazy via `tool_data_table` lookups, so filters pick it up without a tool reload (P2 3's strengthened test on the review branch confirms this).

</details>

<details><summary>Risk Review Advice</summary>

Decide whether "tool loads with empty options" is the intended policy for missing data tables, and whether the PR title/description should say so; that, not the error text, is the real change. Check `DynamicOptions.__init__` in `lib/galaxy/tools/parameters/dynamic_options.py` (eager `parse_column_definitions`) and the deferred-filter skip.

</details>
