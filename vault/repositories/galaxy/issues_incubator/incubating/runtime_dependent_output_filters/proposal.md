# Output filters that depend on runtime values are decided too early

Galaxy decides whether some outputs exist before it can know: the workflow editor guesses for connected values, and map-over lets the first job decide for every job.

In this workflow, `out_1` has the filter `produce_out_1 is True`, and each list element supplies its own `produce_out_1`:

```yaml
class: GalaxyWorkflow
inputs:
  inp: collection
  bools: collection
steps:
  to_bool:
    tool_id: param_value_from_file
    in:
      input1: bools
    state:
      param_type: boolean
  producer:
    tool_id: output_filter_with_input
    in:
      input_1: inp
      produce_out_1: to_bool/boolean_param
  use:
    tool_id: cat1
    in:
      input1: producer/out_1
```

**You can't build it in the editor.** `out_1` isn't offered once `produce_out_1` is connected, because the editor evaluates the filter against a placeholder for the connected value.

**Run from YAML, it depends on list order** (with #25260):

| `bools` | Result |
|---|---|
| `[true, false]` | completes, `out_1` is `[dataset, null]` |
| `[false, true]` | fails with `output_not_found` |

### In the editor

Whether an output is offered depends on how its filter happens to treat that placeholder:

| Filter on a connected value | Offered? |
|---|---|
| `flag`, `sel != "no"`, `input.ext == "txt"` | yes |
| `flag is True`, `flag == True`, `not flag`, `sel == "yes"` | no |

### When mapping

It isn't only connected parameters. `output_filter_by_element` from #25260 has a `txt_only` output with the filter `input_1.ext == "txt"`. Run over a list as a tool:

| List | `txt_only` collection |
|---|---|
| `[txt, tabular]` | `[txt, null]` |
| `[tabular, txt]` | none, the txt result is left loose in the history |

In workflows the first element decides too, since #25201.

## Context

A follow-up to 🔀 #25260, which fills a mapped output's dropped elements with nulls. Related to 🔀 #25201, which made workflow steps and jobs agree on the first element's filters. Narrows 🔀 #7466, which hid filtered outputs in the editor. Related to 🎯 #10006 - outputs missing from the editor because of their filters. Related to 🎯 #21251 - it expected no collection when every element is dropped. Related to 🎯 #24838 - whether tools should run on nulls.

## Proposed Approach

Separate filters that can be decided now from those that depend on a runtime value. A filter decided now says whether the step has the output at all. A filter that depends on runtime means the step has the output, but it may be null, like a step skipped by `when`.

- [ ] **Mapping:** if a filter reads something being mapped over, always create the collection, with nulls for dropped elements. Otherwise check one job, since every job agrees.
- [ ] **Workflow editor:** show an output if its filter depends on a runtime value. Keep hiding it if a filter already rules it out.

Mapping should go first, so outputs the editor newly offers on mapped steps always exist.

<details><summary>Details</summary>

Both could share one check that evaluates a filter to keep, drop or "depends on runtime". `ToolModule.get_all_outputs` (editor) and `ExecutionTracker.plan_implicit_outputs` (mapping) would call it in place of `filter_output`, differing only in which values count as unknown: runtime and connected values in the editor, mapped-over inputs when mapping.

It can evaluate the filter against parameters that raise an error when an unknown value is read. Unlike parsing the expression, this handles nested parameters and short-circuiting: `export and flag` is still dropped when `export` is false.

A connected dataset is known to be present, so `not minimizer_name` (vg giraffe's way of asking "no file connected?") is decidable. Reading anything else about it, such as `.ext` or `len()`, isn't. `isinstance(input, list)`, as suggested in #10006, can't be intercepted this way.

</details>

### Consequences

- **Collections with no results.** Running ImageMagick convert as a tool over a list of PNGs would also create a `splitted_pdf` collection of empty lists. Today it doesn't, which is also what #21251 expected. Workflow steps would get back the collections #25201 removed, now filled with nulls: a step connected to the wrong `fastq_to_fasta` output would run on nulls instead of failing with `output_not_found`.
- **Unmapped steps can still fail.** If an unmapped step drops a newly offered output, a required input connected to it fails with `output_not_found`. #7466 hides such outputs today. Optional inputs are fine since #24155.
- **More nulls reach tools.** #24838 becomes more important.

## Alternative Approaches

Evaluating every job's filter avoids collections with no results, but whether a collection exists would still depend on the data, so the editor couldn't promise it. The proposed approach makes it predictable from the workflow alone.

<details><summary>Alternatives In Detail</summary>

### Alternative: create the collection if any job keeps the output

<details><summary>Description</summary>

#### Details

Evaluate the filter for every job and skip the collection only if all of them drop it.

#### Why the proposed approach is preferred

The output preview expands only the first job, so it would be wrong when only a later job keeps the output. A mapped output could still be missing, failing the steps that need it.

</details>

### Alternative: also mark these outputs optional in the editor

<details><summary>Description</summary>

#### Details

The editor would then refuse to connect them to required single inputs, preventing the unmapped failure.

#### Why the proposed approach is preferred

It would flag connections that work today. In IWC's `dada2_paired`, `removeBimeraDenovo` picks its output with `unqs.ext == "dada2_sequencetable"`, and the steps after it use that output. A warning may be a better fit.

</details>

### Alternative: stop treating filter errors as "keep"

<details><summary>Description</summary>

#### Details

Raise filter errors, as #7465 suggests.

#### Why the proposed approach is preferred

It would expose tool bugs, but doesn't help filters that evaluate cleanly to the wrong answer, like `flag is True`. It would be easier afterwards, since reading an unknown value would no longer look like a tool bug.

</details>

</details>
