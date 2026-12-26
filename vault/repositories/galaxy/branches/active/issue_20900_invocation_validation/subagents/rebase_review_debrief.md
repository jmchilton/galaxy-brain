Run via claude-opus-5-6 at high effort.

**Acted on all five findings.** This is the review still owed for the parts that came after the earlier reviews: the dataset-URL check, the untyped collection inputs, the collection-type check, and the 2026-12-26 rebase. The conflict resolution was found sound. Reviewed at `8cbe7dbabe2`; the fixes are folded into the commits they belong to.

| # | Finding | Relative to dev | Fix |
| --- | --- | --- | --- |
| 1 | A collection given as URLs skipped the collection-type check, so a `paired` request to a `list` input passed while the same `hdca` got a 400. | gap in the new check | `InputModule.validate_input_type(collection_type)` now covers datasets and collections, by id or URL. `HistoryQuery.accepts_collection_type` takes a type string. |
| 2 | With an untyped collection input inside a subworkflow, the parent editor showed the outputs of a tool mapped over it as single datasets and marked valid connections invalid. | **regression from this branch** | `_resolve_collection_type` marks those outputs as a collection of unknown type. The client already treats that as "any collection". |
| 3 | Integer and float inputs with `multiple` skipped the type check: `[5.5]` was recorded as `[5]`, `[true]` as `[1]`. | same as dev | The type check runs first, for each value. |
| 4 | Color inputs were only checked for being a string, but dev's `afa302dc95d` now makes tools reject malformed colors, so a bad one failed later. | gap against newer dev code | Colors go through `ColorToolParameter.from_json`. |
| 5 | Three client comments still said the server defaults a missing type to `list`. | stale | Reworded. |

## Not acted on

- **Deleted library datasets** (`ld`, `ldda`) are still accepted, as on dev. Not requested; a possible follow-up.
- **An accepted `5.0`** is recorded as `5.0` for a single integer input, as on dev. Tools read it as 5.

## Tests for the fixes

- `test_run_with_incompatible_collection_urls_creates_no_history`
- `test_subworkflow_map_over_untyped_collection_input` (unit; its `dataset` case fails without the fix)
- `test_run_with_parameter_input_of_wrong_type`: added `[integer]` with `[5, 5.5]`, and `color` with `#12345`

<details><summary>What the review found sound</summary>

- **Conflict resolution**, compared case by case with dev for `hda`, `hdca`, `ldda`, `ld`, URI and `no_add_to_history`: same copy arguments and the same order of copy, `stage_addition`, `charge_added_datasets`. Library datasets aren't charged twice. One difference: a library dataset with no LDDA returns not-found instead of an access error.
- **Collection types**: 10 declared types against 11 supplied ones follow `accepts` / `can_map_over`.
- **Other users of the implicit `list`**: terminals, input panel, run form, runtime map-over, extraction, CWL import, refactoring, gxformat2 import and export.
- **Dev changes since the old base**: unset optional parameters, subworkflow defaults and `when`, `default_to_first_option`, default file locations, `numeric_default_error`.
- **Landing**: the ownership check runs before run configs are built. `build_workflow_run_configs` has no other callers.

</details>
