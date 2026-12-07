# Workflow editor can't describe a list with null elements

The workflow editor treats a list whose elements may be null as a list that may be missing, so it blocks connections that work and allows ones that don't make sense.

Galaxy's own test workflow for Filter null (`lib/galaxy_test/workflow/filter_null.gxwf.yml`) can't be built in the editor:

```text
input_collection ──▶ cat (mapped, when: $(inputs.when)) ──✗──▶ Filter null

"Cannot connect an optional output to a non-optional input"
```

A mapped `when` step gives a list whose elements may be null. Filter null exists to remove those nulls (#18928), but the editor won't connect the two:

| Connecting a mapped `when` step's output to | Today | Should be |
|---|---|---|
| required single input | no | no |
| optional single input, Pick value | yes | yes |
| **Filter null** | **no** | **yes** |
| **optional list input** | **yes** | **no, the nulls are inside the list** |
| multi-file input | yes | yes for now |

Each output has a single `optional` flag, so the editor can't tell these apart:

- `list<dataset>?`: the list may be missing, such as an optional workflow input.
- `list<dataset?>`: the list exists, but its elements may be null, such as a mapped `when` step.

## Context

Related to 🎯 #22200 - null elements need a place in the documented workflow semantics. Related to 🔀 #25260, which makes mapped outputs with filters another source of lists with null elements. Related to 🔀 #23676 - the editor and backend can disagree on how subworkflows are mapped. Related to 🎯 #24838 - whether tools should run on nulls.

## Proposed Approach

Add lists of optional datasets (`list<dataset?>`) to the editor's collection types. If a step is mapped over a list and its dataset output is optional, the elements are optional, not the list.

- [ ] Define null elements in `collection_semantics.yml`.
- [ ] Use `list<dataset?>` for mapped `when` steps.
- [ ] Let inputs declare that they accept null elements, starting with Filter null, which gives back a `list<dataset>`.
- [ ] Keep it through collection tools: flattening or relabeling a `list<dataset?>` gives a `list<dataset?>`.
- [ ] Carry it out of subworkflows.
- [ ] Use it for mapped outputs whose filters depend on runtime values.

<details><summary>Details</summary>

- **Collection types:** `CollectionTypeDescription` holds a type string and a rank, and is mirrored in Python. Neither has anywhere to record optional elements.
- **Inputs:** to the editor, Filter null looks like any other tool that requires a list. This is probably the hardest part.
- **Subworkflows:** `SubWorkflowModule.get_all_outputs` copies the inner steps' outputs without saying whether the inner step was mapped or has a `when`.
- **Multi-file inputs:** strictly these should refuse too, but IWC's RNA-seq workflows connect `when` steps to MultiQC this way.

Dataset outputs are the simple case. With #25260, what a filter leaves for a dropped element depends on the output:

| Tool output | Mapped type | Dropped element |
|---|---|---|
| dataset | `list` | null |
| `paired` collection | `list:paired` | a pair of nulls |
| discovered `list` collection | `list:list` | an empty inner list, so there's no null to describe |

</details>

### Consequences

Applying this to filtered outputs would flag some connections that work today. If `removeBimeraDenovo` is mapped over a list, its `unqs.ext`-filtered output couldn't go straight to `assignTaxonomyAddspecies`, even when every element has data. Opening such a workflow would show errors and warn on saving.

## Alternative Approaches

Letting Filter null accept optional outputs would fix the example with much less work, and could come first. It wouldn't stop nulls from going to optional list inputs, and filtered outputs would have no better type.

<details><summary>Alternatives In Detail</summary>

### Alternative: special-case Filter null

<details><summary>Description</summary>

#### Details

Exempt Filter null's input from the rule against connecting optional outputs to required inputs.

#### Why the proposed approach is preferred

It handles one tool and one connection. The editor still wouldn't know which lists contain nulls, so it couldn't keep them from inputs that don't expect them.

</details>

### Alternative: handle nulls when tools run

<details><summary>Description</summary>

#### Details

Skip or fail tools that get a null through a required input, as #24838 discusses.

#### Why the proposed approach is preferred

Both are useful, but this wouldn't make Filter null connectable, and authors would only find mistakes by running the workflow.

</details>

</details>

---

# Notes for preparing (not part of the issue)

Queued 2026-12-07 from the [#25260 review](../../../reviews/active/25260/index.md) at John's request; `list<dataset?>` is John's idea. Split from [runtime_dependent_output_filters](../runtime_dependent_output_filters/index.md) after a subagent review found it a separate, larger design. They can be filed in either order; if that one is filed first, add its number to Context and the last checkbox.

- Ran, in vitest against `terminals.ts` (#25260 head; no diff from dev): the table's "Today" column except Pick value, whose inputs are optional single inputs by reading. Used a fixture with Filter null's inputs (`filter_failed`: required `list,list:paired`), and an optional list input. Not clicked through in a browser.
- Ran, on #25260 (subagent): the dropped-element table, and Filter null removing the nulls of a filtered mapped output.
- Read, not run: `filter_null.gxwf.yml`, the subworkflow claim, the save warning (`Index.vue:853`; saving still works), `assignTaxonomyAddspecies`'s `seqs` being required. What a `when`-skipped step leaves for collection outputs wasn't checked.
- None of the 132 workflows in the local IWC checkout connects a `when` step directly to Filter null. Many use Pick value.
- Nothing in "Should be" or Proposed Approach is built. Size guess: several PRs.
- The TypeScript `connection-validation` and `workflow-graph` packages may need the same rule; not read.
- #24155's discussion has John's thinking on nulls. Don't @-mention anyone.
