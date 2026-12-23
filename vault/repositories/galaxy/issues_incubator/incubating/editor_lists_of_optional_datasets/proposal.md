# Workflow editor can't describe a list with null elements

The workflow editor treats a list whose elements may be null as a list that may be missing, so it allows connections that don't make sense and blocks ones that do.

When a step with a `when` is mapped over a list of datasets, the result is always a list, but its elements may be null:

```text
samples ─────┐
             ├──▶ cat (mapped, when: $(inputs.should_run)) ──▶ [dataset, null, dataset]
should_run ──┘
```

| Connecting that list to               | Today            | Should be                                        |
| ------------------------------------- | ---------------- | ------------------------------------------------ |
| Filter null                           | no, until #24435 | yes                                              |
| **Sort collection, then Filter null** | **no**           | **yes, sorting keeps the nulls**                 |
| **optional list input**               | **yes**          | **no, the list isn't missing; its elements are** |
| optional single input, Pick value     | yes              | yes                                              |

Filtering before sorting avoids the second row, but nothing stops the third. Today the tool can read the nulls as data; with #25261, a list mixing nulls and datasets fails the workflow.

Each output has a single `optional` flag, so the editor can't tell these apart:

- `list<dataset>?`: the list may be missing, such as an optional workflow input.
- `list<dataset?>`: the list exists, but its elements may be null, such as the output above.

## Context

An extension to 🔀 #24435, which lets Filter null accept these lists. Related to 🔀 #25261, which skips or fails steps that receive nulls. Related to 🔀 #25260, which makes mapped outputs with filters another source of these lists. Related to 🎯 #22200 - null elements need a place in the documented workflow semantics. Related to 🎯 #24838 - whether tools should run on nulls.

## Proposed Approach

Add lists of optional datasets (`list<dataset?>`) to the editor's collection types. If a step is mapped over a list and its dataset output is optional, the elements are optional, not the list. Collection inputs accept these lists only if they declare it, as #24435 does for Filter null.

- [ ] Define null elements in `collection_semantics.yml`.
- [ ] Use `list<dataset?>` for mapped `when` steps.
- [ ] Keep it through collection tools: sorting, flattening or relabeling a `list<dataset?>` gives a `list<dataset?>`. Filter null gives a `list<dataset>`.
- [ ] Carry it out of subworkflows.
- [ ] Use it for mapped outputs whose filters depend on runtime values.

<details><summary>Details</summary>

- **Collection types:** `CollectionTypeDescription` holds a type string and a rank, and is mirrored in Python. Neither has anywhere to record optional elements.
- **Collection tools:** Sort collection's output isn't marked optional, so letting it accept nulls without tracking them would [hide them from later steps](https://github.com/galaxyproject/galaxy/pull/24435#issuecomment-7479921723).
- **Required single inputs:** the editor refuses these lists today. With #25261, mapping over one would skip the null elements and give another `list<dataset?>`, so the editor could allow it.
- **Multi-file inputs:** strictly these should refuse nulls, but the editor allows them today and IWC's RNA-seq workflows connect `when` steps to MultiQC this way.
- **Subworkflows:** `SubWorkflowModule.get_all_outputs` copies the inner steps' outputs without saying whether the inner step was mapped or has a `when`.

Dataset outputs are the simple case. With #25260, what a filter leaves for a dropped element depends on the output:

| Tool output | Mapped type | Dropped element |
|---|---|---|
| dataset | `list` | null |
| `paired` collection | `list:paired` | a pair of nulls |
| discovered `list` collection | `list:list` | an empty inner list, so there's no null to describe |

</details>

### Consequences

Some existing workflows would show errors when opened and warn on saving. Connections from mapped `when` steps to optional list inputs would be flagged, even if the `when` is always true.

So would some filtered outputs that work today. If `removeBimeraDenovo` is mapped over a list, its `unqs.ext`-filtered output couldn't go straight to `assignTaxonomyAddspecies`, even when every element has data.

## Alternative Approaches

Declaring more inputs that accept nulls, or handling nulls only when tools run, would each be less work. Neither lets the editor follow nulls from step to step, so authors would still find mistakes by running the workflow.

<details><summary>Alternatives In Detail</summary>

### Alternative: only declare inputs that accept nulls

<details><summary>Description</summary>

#### Details

Extend #24435's `accepts_null_elements` to Sort collection and other collection tools.

#### Why the proposed approach is preferred

Their outputs would look like ordinary lists, so the editor would stop warning about the nulls in them.

</details>

### Alternative: handle nulls when tools run

<details><summary>Description</summary>

#### Details

Skip or fail steps that receive nulls, as #25261 does.

#### Why the proposed approach is preferred

Both are useful, but #25261 can only report a list that mixes nulls and datasets once the workflow is running. It also lets optional list inputs receive lists of only nulls.

</details>

</details>
