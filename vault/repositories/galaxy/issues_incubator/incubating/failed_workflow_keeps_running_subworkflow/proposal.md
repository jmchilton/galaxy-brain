# Subworkflow keeps starting jobs after its workflow has failed

When a workflow run fails, a subworkflow that still has steps waiting keeps going, and Galaxy starts jobs for those steps.

This workflow has a subworkflow with two steps, followed by a step that makes the run fail:

```text
outer workflow
├─ pick_lines (subworkflow)
│  ├─ read_number    one job: reads a number from a file
│  └─ pick           one job: needs that number, so it waits for read_number
└─ broken_step       has an invalid `when`, so the run fails when Galaxy gets to it
```

`broken_step` makes the run fail while `read_number` is still running, so `pick` should never start. It does:

| Time | What happened | Should it happen? |
| --- | --- | --- |
| 0 s | the `read_number` job starts | yes ✅ |
| 1 s | `broken_step` can't be scheduled, and the invocation becomes `failed` | yes ✅ |
| 3 s | the `read_number` job finishes, then **the `pick` job starts and runs** | no ❌, the run failed 2 seconds earlier |

With `read_number` and `pick` directly in the outer workflow, instead of in a subworkflow, `pick` is not started.

The outer invocation stays `failed`, while the subworkflow's own invocation goes on to `completed`. Here that costs one extra job. In a larger subworkflow, all the steps that are left can run, long after the user was told that the run failed.

## Workflow

```yaml
class: GalaxyWorkflow
inputs:
  number: data
  text: data
outputs: {}
steps:
  pick_lines:
    run:
      class: GalaxyWorkflow
      inputs:
        number: data
        text: data
      outputs: {}
      steps:
        read_number:
          tool_id: param_value_from_file
          in:
            input1: number
          state:
            param_type: integer
        pick:  # waits for the read_number job
          tool_id: random_lines1
          in:
            input: text
            num_lines: read_number/integer_param
    in:
      number: number
      text: text
  broken_step:  # fails to schedule
    tool_id: cat1
    in:
      input1: text
    when: $("not a boolean")
```

Run it with `number` set to a text file containing `2`, and `text` set to a text file with three lines. The condition of `broken_step` is a string instead of a boolean, which is a simple way to get a step that can't be scheduled.

Reproduced on `release_26.2` (6724495c325). The code under Cause is the same in every release branch since 23.2 and on `dev`, but only `release_26.2` was tested.

<details><summary>Cause</summary>

A subworkflow has its own invocation, which gets [the same handler and scheduler](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/workflow/run.py#L811-L813) as the outer one. When the outer invocation fails, [only its own state changes](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/workflow/run.py#L109-L129), so the subworkflow's invocation is still active. The scheduler [selects active invocations by state, scheduler and handler](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/model/__init__.py#L10722-L10745), without looking at the outer invocation, so it picks up the subworkflow's invocation and continues it.

It does so without the outer workflow's information: what the subworkflow was mapped over, and the result of its `when` condition. In another run, the condition of a mapped subworkflow was false, and the run failed on an error while scheduling the step inside it. The scheduler then continued the subworkflow without the condition, and that step ran three jobs instead of being skipped.

</details>

## Context

- Found while working on 🌿 [`conditional_subworkflow_map_over_26_2`](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2), which does not address it.
