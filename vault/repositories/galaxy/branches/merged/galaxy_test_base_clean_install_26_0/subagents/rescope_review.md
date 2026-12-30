Run via Fable 5.2 at high effort.

# Review of the re-scope

The review found the dependency lines right and every direct import declared. I acted on all four findings: rewrote the commit message's merge-forward paragraph, rewrote the record's Merge forward section, committed the `galaxy-tool-util-models>=26.0` bound, and moved the new lines so `release_26.1` conflicts only on `gxformat2`.

Not acted on, all outside the two packages' declared-import bug:

- `jsonschema` has no floor though `json_schema_utils.py:57,64` needs 4.18 or later. Existing line, not an undeclared import.
- From `release_26.1`, `galaxy_test/selenium/test_workflow_run.py` imports `galaxy.tools.parameters.pagination` from `galaxy-app`, undeclared. Not on this base.
- From `release_26.1`, the selenium tree declares `gxformat2` without importing it. Not on this base.

The review covered `dc92076e95a`; the fixes above made it `72d6fe79828`.

<details>
<summary>Details</summary>

Full review: [rescope_review_raw.md](rescope_review_raw.md).

</details>
