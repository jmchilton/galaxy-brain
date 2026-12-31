# Conditional subworkflow mapped over a nested list runs for the wrong datasets

When a subworkflow with a `when` condition is mapped over a `list:list`, it can run for datasets whose condition is false and skip datasets whose condition is true, without an error.

Here the input is a `list:list` of four small files, two in each inner list. The subworkflow copies one file, and its condition is that the file contains `true`:

| Dataset | File contains | Expected | Actual |
| --- | --- | --- | --- |
| `group1` / `a` | `true` | copied | copied ✅ |
| `group1` / `b` | `false` | skipped | copied ❌ |
| `group2` / `c` | `false` | skipped | skipped ✅ |
| `group2` / `d` | `true` | copied | skipped ❌ |

The invocation reports no error, and the output has the right shape, with a placeholder dataset containing `null` for each skipped file. The one for `d` looks just like one for a file that was meant to be skipped. In a real workflow, `d` would be a sample that passed its check and got no results.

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

`read_flag` is not the problem: with the same `read_flag` step, a conditional tool step runs for the right files.

Reproduced on `release_26.2` (6724495c325). The same code is in every release branch since 23.0 and on `dev`, but I only ran it on `release_26.2`.

<details><summary>Cause</summary>

Galaxy evaluates the condition once per dataset, giving `[true, false, false, true]`. A step inside the subworkflow then [looks up its value by position in the outermost list](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/model/dataset_collections/structure.py#L118-L135) and uses it for everything in that inner list. So both files in `group1` get the first value, `true`, and both files in `group2` get the second, `false`. In a flat list the two positions are the same.

</details>

## Context

- 🌿 [`conditional_subworkflow_nested_list_26_2`](https://github.com/jmchilton/galaxy/tree/conditional_subworkflow_nested_list_26_2) fixes this on `release_26.2` and adds a test workflow for this case.
