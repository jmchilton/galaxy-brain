# Normal review: re-scope phase 1 (outputs preview)

Run via Opus 5.5 at default effort, on `1a02e49f39f`.

The review found no security issues and called the commit sound. I'll act on these after phase 2 lands, since it is editing the same worktree:

- **Finding 1, `format` nulled too broadly.** Leave `format` unset only when the first job drops the output and the format comes from job inputs: `format="input"`, `format_source`, `change_format`, or actions that change the format. A literal format such as `txt_only`'s `txt` stays known. Flip the test so it expects `"txt"`, add a `format_source` case if a test tool has one, and narrow the schema description and the docstring to match.
- **Finding 2, description of dynamic collections.** A dropping job fills a discovered collection with an empty collection, not null datasets. Reword the description to say so.
- **Minor.** Make `ImplicitOutputPlan.elements_may_be_null` a required field.

Not acted on:

- **Finding 3: batched runs without a collection map-over.** The preview shows only the first job's outputs. That predates this branch, and its new words for "varies per job" cover only mapped runs. A follow-up candidate.
- **Finding 4: the workflow editor has no "may be null" flag.** Outside the commit's scope. The editor's `list<dataset?>` typing is in the incubator record.

<details><summary>Findings</summary>

1. **Medium-low, `output_planning.py:379`.** The preview drops `format` for any RUNTIME output the first job doesn't create. `output_filter_by_element`'s `txt_only` declares `format="txt"`. Over [txt, table] the preview says `txt`; over [table, txt] it says `null`, and the client shows "datatype set when the job runs". `test_map_over_where_first_job_drops_output_leaves_its_format_unknown` pins that loss of information. The rule is right only for formats that come from job inputs.
2. **Low, `schema/tool_outputs.py:66-71`.** A dynamic-structure collection output gets an empty collection (`element_identifiers=[]`), not a collection of nulls.
3. **Low, existing behaviour.** For a batch without a collection map-over, the preview reports only the first job, so an output that later jobs create can vanish from it.
4. **Low, follow-up.** `get_all_outputs` keeps RUNTIME outputs with no flag. Only the tool form gets the hint.

Checks the reviewer confirmed:

- `elements_may_be_null` follows the same unknown inputs as `precreate_output_collections`.
- The regenerated `schema.ts` is byte-identical to a fresh regeneration.
- The preview API exists only on dev, and its one consumer handles a null `format`.
- The client test tells the two cases apart.
- The API tests are good, apart from the test pinning finding 1.

Minor: `ImplicitOutputPlan.elements_may_be_null` defaults to False although its one construction site always sets it.

</details>
