# Skipping a nested subworkflow also skips unrelated steps after it

When a mapped subworkflow contains an optional nested subworkflow, skipping the nested one can also skip later steps that have no condition and don't depend on it.

In this workflow, the subworkflow `per_sample` is mapped over two samples. The table lists its three steps in the order they are scheduled. Only `optional_notes`, a nested subworkflow that copies a notes file, has a condition: it runs if the user sets `copy_the_notes` to `true`. Here it is `false`:

| Step in `per_sample` | Input | Expected | Actual |
| --- | --- | --- | --- |
| `first_copy` | the sample | runs for both samples | runs for both samples ✅ |
| `optional_notes` | the notes file | skipped | skipped ✅ |
| `second_copy` | output of `first_copy` | runs for both samples | skipped for both samples ❌ |

The invocation reports no error. The user only turned off the notes, but got no results for any sample.

`second_copy` runs correctly if any one of these changes:

- `copy_the_notes` is `true`;
- the condition is on a tool step instead of a nested subworkflow;
- `optional_notes` copies the sample instead of the notes file;
- `per_sample` is given a single dataset instead of a list.

## Workflow

```yaml
class: GalaxyWorkflow
inputs:
  samples:
    type: collection
    collection_type: list
  notes: data
  copy_the_notes: boolean
outputs:
  second_copies:
    outputSource: per_sample/second
steps:
  per_sample:  # mapped over samples
    run:
      class: GalaxyWorkflow
      inputs:
        sample: data
        notes: data
        copy_the_notes: boolean
      outputs:
        second:
          outputSource: second_copy/out_file1
      steps:
        first_copy:
          tool_id: cat1
          in:
            input1: sample
        optional_notes:  # doesn't use the sample
          run:
            class: GalaxyWorkflow
            inputs:
              notes: data
              copy_the_notes: boolean
            outputs: {}
            steps:
              copy_notes:
                tool_id: cat1
                in:
                  input1: notes
          in:
            notes: notes
            copy_the_notes: copy_the_notes
          when: $(inputs.copy_the_notes)
        second_copy:  # uses only first_copy
          tool_id: cat1
          in:
            input1: first_copy/out_file1
    in:
      sample: samples
      notes: notes
      copy_the_notes: copy_the_notes
```

Reproduced on `release_26.2` (6724495c325). The same code is in every release branch since 23.0 and on `dev`, but I only ran it on `release_26.2`.

<details><summary>Cause</summary>

The steps in `per_sample` share one record of what it is mapped over, including a `when` value for each sample. `optional_notes` isn't connected to a mapped input, so it [falls back to that shared record](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/workflow/map_over.py#L53) and [writes its own result, `[false, false]`, into it](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/workflow/modules.py#L1105-L1106). Steps scheduled later read those values as their own. `first_copy` was scheduled earlier, so it isn't affected.

</details>

## Context

- Found while working on 🌿 [`conditional_subworkflow_map_over_26_2`](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2), which has a test workflow for this case.
