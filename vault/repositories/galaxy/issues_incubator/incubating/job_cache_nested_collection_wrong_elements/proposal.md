# Reusing cached jobs puts the wrong elements in a nested output collection

When a tool that outputs a collection is mapped over a nested list and Galaxy reuses its earlier jobs, the output has the wrong structure and some results are missing, without an error.

Here the input is a `list:list` of four files. The tool, `collection_creates_pair` (a Galaxy test tool), splits one file into a `paired` collection, so it runs four jobs. It is run twice on the same input, the second time with the option to reuse jobs (`use_cached_job`). Both runs should give the same output:

```text
Input            First run (correct)           Second run, reusing jobs (wrong)
list:list        list:list:paired              list:list:paired
├─ o0            ├─ o0                         ├─ o0
│  ├─ a          │  ├─ a: forward, reverse     │     forward, reverse  (from a)
│  └─ b          │  └─ b: forward, reverse     │
└─ o1            └─ o1                         └─ o1
   ├─ c             ├─ c: forward, reverse           forward, reverse  (from b)
   └─ d             └─ d: forward, reverse
```

In the second run, `o0` and `o1` are each a single pair instead of a list of two pairs:

- `o1` contains the result for `b`, which belongs in `o0` ❌
- the results for `c` and `d` are missing ❌
- nothing shows that it went wrong: the collection is still labelled `list:list:paired`, and all four jobs are `ok` ❌

This happens both when the tool is run on its own and when it is a step in a workflow.

Reusing jobs gives the correct output for:

- the same tool mapped over a flat `list`;
- a tool that outputs a single dataset (`cat1`) mapped over the same `list:list`.

## To reproduce

```yaml
class: GalaxyWorkflow
inputs:
  files:
    type: collection
    collection_type: list:list
outputs:
  pairs:
    outputSource: split/paired_output
steps:
  split:
    tool_id: collection_creates_pair
    in:
      input1: files
```

Run it on a `list:list` with two lists of two text files. Then run it again on the same collection with `use_cached_job: true`, and compare the two `pairs` collections.

Reproduced on `release_26.2` (6724495c325). The code under Cause is the same in every release branch since 20.09 and on `dev`, but only `release_26.2` was tested.

<details><summary>Cause</summary>

The reused jobs are numbered 0 to 3, one for each input file. When Galaxy creates the output collection, it [goes through the outer lists and uses each list's position as the job number](https://github.com/galaxyproject/galaxy/blob/6724495c32523f07743eb5dab77b86cdf3a8ab92/lib/galaxy/managers/collections.py#L145-L156). So the pair from job 0 (`a`) takes the place of the whole list `o0`, and the pair from job 1 (`b`) takes the place of `o1`. Jobs 2 and 3 are never used. In a flat list, the position and the job number are the same, so the output is correct.

</details>

## Context

- Related to 🎯 #15083 - the code under Cause also raises a `KeyError`, even without job reuse, when there are more outer lists than jobs.
