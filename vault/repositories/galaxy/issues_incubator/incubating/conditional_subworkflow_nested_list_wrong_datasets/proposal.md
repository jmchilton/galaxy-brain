# Conditional subworkflow mapped over a nested list runs for the wrong datasets

When a subworkflow with a `when` condition is mapped over a `list:list`, some datasets whose condition is false are run, others whose condition is true are skipped, and Galaxy reports no error.

Here four small files are in a `list:list`. Each contains `true` or `false`. The subworkflow copies one file and should run only when that file contains `true`:

| Dataset | Contains (`when` value) | Expected | Actual |
| --- | --- | --- | --- |
| `group1` / `a` | `true` | copied | copied ✅ |
| `group1` / `b` | `false` | skipped | copied ❌ |
| `group2` / `c` | `false` | skipped | skipped ✅ |
| `group2` / `d` | `true` | copied | skipped ❌ |

The invocation is scheduled normally and the output has the right shape, so nothing shows that `b` was run and `d` was dropped. In a real workflow, `d` would be a sample that passed its check and got no results.

The condition works in the two closest cases, with the same four files:

- in a flat `list` instead of a `list:list`, `a` and `d` are copied, and `b` and `c` are skipped;
- in the `list:list`, with the condition on a tool step instead of a subworkflow, the result is also correct.

## Workflow

```yaml
class: GalaxyWorkflow
inputs:
  files:
    type: collection
    collection_type: list:list
outputs:
  copies:
    outputSource: copy_if_true/copied
steps:
  read_flag:  # reads true or false from each file
    tool_id: param_value_from_file
    in:
      input1: files
    state:
      param_type: boolean
  copy_if_true:  # mapped over all four files
    run:
      class: GalaxyWorkflow
      inputs:
        file: data
        flag: boolean
      outputs:
        copied:
          outputSource: copy/out_file1
      steps:
        copy:
          tool_id: cat1
          in:
            input1: file
    in:
      file: files
      flag: read_flag/boolean_param
    when: $(inputs.flag)
```

The four `read_flag` jobs read the right values. The `copy` step then runs for `a` and `b`, and skips `c` and `d`.

Reproduced on `release_26.2` (6724495c325). The lookup responsible is in every release branch since 23.0 and on `dev`, but I only ran it on `release_26.2`.

<details><summary>Cause</summary>

Galaxy evaluates the condition once per dataset, giving `[true, false, false, true]`. A step inside the subworkflow then [looks up its value by position in the outermost list](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/model/dataset_collections/structure.py#L118-L135) and uses it for everything in that inner list. So both files in `group1` get the first value, `true`, and both files in `group2` get the second, `false`. In a flat list the two positions are the same.

</details>

## Context

- Found while working on 🌿 [`conditional_subworkflow_map_over_26_2`](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_map_over_26_2), which has a test workflow for this case.
