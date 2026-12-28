# Conditional subworkflow without outputs ignores its condition after a delay

Found while reproducing [`failed_workflow_keeps_running_subworkflow`](../failed_workflow_keeps_running_subworkflow/index.md). Not reviewed, and no duplicate search beyond the ones for that record.

A subworkflow with `when` is mapped over samples `a` (`true`) and `b` (`false`). Inside, `read_again` runs a job on the sample, and `copy` waits for its result. `copy` has its own condition, which is true for both samples (for `b`, it compares the skipped step's `null`).

| Subworkflow's `copy` output | Jobs of `copy` | Invocation |
| --- | --- | --- |
| is a workflow output | `a` ok, `b` skipped (correct) | completed |
| not a workflow output | `a` ok, **`b` ok** | completed |

Run on `release_26.2` at 6724495c325. When no output of the subworkflow is needed, the outer invocation is `scheduled` as soon as the subworkflow is delayed. The scheduler then continues the subworkflow's invocation on its own, without the `when` values or the mapping of the outer step. It is the same mechanism as in the failed-workflow record, but in a run that succeeds, so stopping subworkflows of failed runs would not fix it.

To check when preparing: a simpler workflow where `copy` needs no condition of its own, and whether a step without mapped inputs runs once instead of once per sample.

<details><summary>Workflow</summary>

```yaml
class: GalaxyWorkflow
inputs:
  samples: {type: collection, collection_type: list}
outputs: {}
steps:
  read_flag:
    tool_id: param_value_from_file
    in: {input1: samples}
    state: {param_type: boolean}
  per_sample:
    run:
      class: GalaxyWorkflow
      inputs: {sample: data, flag: boolean}
      outputs: {}
      steps:
        read_again:
          tool_id: param_value_from_file
          in: {input1: sample}
          state: {param_type: boolean}
        copy:
          tool_id: cat1
          in: {input1: sample, value: read_again/boolean_param}
          when: $(inputs.value !== false)
    in: {sample: samples, flag: read_flag/boolean_param}
    when: $(inputs.flag)
```

</details>
