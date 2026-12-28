# Mapped subworkflow fails when a step inside maps over a longer list

When a subworkflow is mapped over one list and a step inside it maps over another, longer list, the invocation can fail with an `IndexError`.

In this workflow, the subworkflow `per_sample` is mapped over the list `samples`. It also gets a second list, `references`, and its only step copies each dataset in that list. A real subworkflow would use the sample too, but that isn't needed to trigger the failure.

I ran it four times, changing only the number of datasets in each list. All four runs should complete:

| `samples` | `references` | Invocation | Workflow output |
| --- | --- | --- | --- |
| 1 | 3 | completes ✅ | 3 copies |
| 2 | 3 | fails ❌ | none |
| 3 | 3 | completes ✅ | 3 copies |
| 3 | 2 | completes ✅ | 2 copies |

So a workflow that worked with three samples fails with two. The only message on the invocation is `unexpected_failure`, without a step or details. The `IndexError` is only in the server log.

## Workflow

```yaml
class: GalaxyWorkflow
inputs:
  samples:
    type: collection
    collection_type: list
  references:
    type: collection
    collection_type: list
outputs:
  copies:
    outputSource: per_sample/copied
steps:
  per_sample:  # mapped over samples
    run:
      class: GalaxyWorkflow
      inputs:
        sample: data
        references:
          type: collection
          collection_type: list
      outputs:
        copied:
          outputSource: copy_reference/out_file1
      steps:
        copy_reference:  # maps over references
          tool_id: cat1
          in:
            input1: references
    in:
      sample: samples
      references: references
```

Reproduced on `release_26.2` (6724495c325). The same code is in every release branch since 23.1 and on `dev`, but I only ran it on `release_26.2`.

<details><summary>Traceback</summary>

```text
Failed to schedule WorkflowInvocation[...], problem occurred on WorkflowStep[index=2,type=tool,label=copy_reference,...]. Failure reason: IndexError: list index out of range
...
Failed to execute scheduled workflow.
Traceback (most recent call last):
  ...
  File "lib/galaxy/workflow/modules.py", line 3523, in execute
    for iteration_elements, when_value in iteration_elements_iter:
  File "lib/galaxy/model/dataset_collections/structure.py", line 128, in _walk_collections
    when_value = self.when_values[index]
IndexError: list index out of range
```

</details>

<details><summary>Cause</summary>

Galaxy keeps a list with the result of the subworkflow's `when` condition for each sample. It does so even if there is no condition, as here, where the list is `[None, None]`. The step inside [looks up a value for each reference](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/model/dataset_collections/structure.py#L118-L135) in that list, by position, and there is none for the third. With one sample, the single value is used for every reference. With three samples, the list is long enough.

After the failure, the scheduler picks up the subworkflow's own invocation separately and runs the three copy jobs. Their results don't become the workflow's output.

</details>

## Context

- Bug also described in 🔀 #23369, which was closed without a fix being merged.
- Related to 🔀 #23426 and 🔀 #23676 - they ask how many times a step like `copy_reference` should run and what shape its output should have. This issue is only about the failure, which is wrong under either answer.
- Found while working on 🌿 [`conditional_subworkflow_map_over_26_2`](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2), which has a test workflow for this case.
