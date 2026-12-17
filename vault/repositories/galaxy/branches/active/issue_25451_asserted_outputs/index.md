---
upstream_base_branch: dev
parent_branch: issue_25451_runtime_output_filters
related_records:
  - galaxy/issues/25451
  - galaxy/issues_incubator/editor_lists_of_optional_datasets
---
# Let workflow authors assert a step output is present (#25451 add-on B)

- [Open PR](https://github.com/jmchilton/galaxy/compare/issue_25451_runtime_output_filters...issue_25451_asserted_outputs?expand=1) (against the parent on the fork; the parent isn't upstream yet)
- [View on GitHub](https://github.com/jmchilton/galaxy/tree/issue_25451_asserted_outputs)

## Status

Implemented 2026-12-17 at `75c241e3888` on the parent's pre-rewrite head `df8c93e6472` (same tree as `8005a78deef`); [debrief](initial_implementation_debrief.md). Reviewed; review fixes through `d178e401a56` ([review](subagents/normal_review_1.md)). Rebased 2026-12-17 onto the parent's re-hardened head `cb06441fb44`, review fixes squashed; head `0c34a603d13` (see the debrief's rebase sections). Not hardened. The parent's [addons](../issue_25451_runtime_output_filters/addons.md) recommends taking it if per-output guarantees are wanted; John decides. Open questions: gxformat2 key name, model-operation steps.

No PR.

No CI yet.

## Decisions

- Optional add-on to the base, independent of add-on A, requested by John (via the gx-issues-af session). Comparison: [addons](../issue_25451_runtime_output_filters/addons.md).
- A per-step, per-output flag on the step's `out` entry (.ga and gxformat2), stored like a post job action. It is enforced in the tool action at job creation, before post job actions: a filter or `when` dropping an asserted output fails that job (that element's job when mapped). Never a silent null.
- In the editor, asserted outputs are offered and not optional. Asserting an output whose filter is already decided absent is rejected.
- Out of scope: outputs missing after the job runs (discovered collections, `from_work_dir`), and full element-optional typing.
