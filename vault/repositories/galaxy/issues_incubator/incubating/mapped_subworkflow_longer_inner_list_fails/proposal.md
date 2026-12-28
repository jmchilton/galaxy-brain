# Mapped subworkflow fails when a step inside maps over a longer list

If a subworkflow is mapped over one list and a step inside it maps over another, longer list, the invocation fails with an `IndexError`.

In this workflow, `per_sample` is mapped over `samples`, and a step inside it copies each dataset in `references`. There are no conditional steps. Only the number of datasets differs between these runs:

| `samples` | `references` | Result |
| --- | --- | --- |
| 1 | 3 | completes ✅ |
| 2 | 3 | invocation fails ❌ |
| 3 | 3 | completes ✅ |
| 3 | 2 | completes ✅ |

So a workflow that worked with three samples fails with two. The user is told only that an unexpected failure occurred: the invocation message has no step and no details. The `IndexError` is in the server log. The three copy jobs still run afterwards, but the workflow gets no output.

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

A real subworkflow would also use `sample` in other steps. They aren't needed to trigger the failure.

Reproduced on `release_26.2` (6724495c325). The lookup that fails is in every release branch since 23.0 and on `dev`, but I only ran it on `release_26.2`.

<details><summary>Traceback</summary>

```text
Failed to schedule WorkflowInvocation[...], problem occurred on WorkflowStep[index=2,type=tool,label=copy_reference,...]. Failure reason: IndexError: list index out of range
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

Galaxy keeps one `when` value per sample, even when the subworkflow has no condition; here that is `[None, None]`. The step inside [looks up a value for each reference](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/model/dataset_collections/structure.py#L118-L135) in that list, and there is none for the third. With one sample, the single value is used for every reference. With three, there happen to be enough.

</details>

## Context

- Related to 🔀 #23426 and 🔀 #23676 - they are about how many times a step like this should run and what shape its output should have. This issue is only about the failure, which should not happen under either answer.
- Found while working on 🌿 [`conditional_subworkflow_map_over_26_2`](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2), which has a test workflow for this case.
