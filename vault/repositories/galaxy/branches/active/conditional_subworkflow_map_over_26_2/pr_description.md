Fix conditional subworkflows mapped over nested lists, which ran for datasets whose `when` value was false and skipped datasets whose value was true.

Take a subworkflow whose only step copies a dataset. The subworkflow itself has `when: $(inputs.should_run)`. Map it over a list of two lists, `outer1` and `outer2`, with two datasets each and a `should_run` value for each dataset:

| Dataset | `should_run` | On `release_26.2` | With this PR |
|---|---|---|---|
| `outer1/run` | true | copied | copied |
| `outer1/skip` | false | ❌ copied | skipped |
| `outer2/skip` | false | skipped | skipped |
| `outer2/run` | true | ❌ **skipped** | copied |

The invocation finishes without an error, so nothing tells the user that one result is missing and another shouldn't be there. This is the new framework workflow `subworkflow_conditional_map_over_nested_list`.

The subworkflow gets four `when` values, one per execution. The steps inside then looked them up by the index of the outer list, so both datasets of `outer1` got the first value and both datasets of `outer2` got the second. ***A `when` value belongs to one execution of the subworkflow, not to a collection. Now each execution of a step inside gets the value of the subworkflow execution it is part of.*** With a flat list the lookup was already right, unless a step inside maps over some other list.

Two more bugs come from the same handling of these values. ***The first one also hits workflows without any `when`.***

| Workflow | On `release_26.2` | With this PR |
|---|---|---|
| A subworkflow takes a sample and a list of references. It is mapped over 2 samples, and a step inside runs once per reference, for 3 references. | ❌ fails with "an unexpected failure occurred" (`IndexError` in the log) | runs |
| A mapped subworkflow contains a nested subworkflow that takes none of the mapped data, only a boolean, and its `when` is false. Other steps come after it. | ❌ the later steps are skipped too | only the nested subworkflow is skipped |

***This doesn't change which collections a step maps over or the shape of any output. It changes which executions run and which are skipped, stops the crash, and makes some ambiguous workflows fail.***

## Some workflows now fail instead of using the wrong value

Sometimes no single `when` value applies to a step. Say a step inside takes a whole inner list at once, and the list holds one dataset to run and one to skip. Should the step run? Galaxy used to pick a value by the list's position, which can belong to a dataset in another list. The invocation now fails, and the message comes with the step it happened at:

> Cannot tell whether to run or skip this step. The 'when' condition of the subworkflow it is in is true for some elements of the mapped-over collection and false for others. This step takes a whole inner collection at once or maps over another collection, so no single value applies to it.

***So a workflow that completed before can now fail.*** That happens only if the `when` values differ, and:

- a step inside takes whole inner lists, and the values within one of them differ or one of them is empty. An empty list has no value of its own. In a few of those cases the value picked by position happened to be right.
- or the subworkflow is mapped over nested lists, and a step inside maps over an unrelated list that doesn't lead to one value for each of its elements.

***Two things are still wrong:***

- ***A step that fails this way still runs its jobs***, even for datasets that should be skipped. Galaxy marks only the parent invocation as failed. It then schedules the subworkflow's own invocation separately, as if it weren't mapped or conditional. `release_26.2` does this after the `IndexError` too.
- If the `when` values differ and a step inside maps over an unrelated collection, the two are still matched by position when that gives one value for each element. A subworkflow mapped over a list of 3, with a step inside that maps over an unrelated list of 3 or 2, is an example. If the unrelated list has 4 elements, the invocation now fails with the message above instead of the `IndexError`.

<details><summary>How it works, and the tests</summary>

**First commit: baseline tests**
- Unit tests for how a step in a mapped subworkflow maps over empty, flat and nested lists. They also pass on `release_26.2`.

**Second commit: one value per execution**
- The values move from the structure trees to `MatchingCollections`. They are kept in the order `walk_collections` visits the executions, so each one belongs to a job the step produces, not to a collection.
- `when_values_from` passes them to the steps of the subworkflow. An execution's coordinate, such as `(1, 0)`, starts with the coordinate of the subworkflow execution it belongs to. If that doesn't lead to a single value, it raises the message above.
- An unconditional subworkflow also records a value per execution, all `None`. A step inside with a longer list ran off the end of those. Now values that are all the same apply to every execution, whatever the step maps over.
- `ToolModule.execute` loses an inner `if when_value is not False:`. The `if` around it already checks that.

**Third commit: no sharing between steps**
- A step without mapped inputs of its own uses the subworkflow's `MatchingCollections` object itself. A nested subworkflow wrote its `when` values onto it, and every later step read them. It now sets them on a copy.

**Tests**
- Three framework workflows, one for each bug. All three fail on `release_26.2`: one on the wrong contents, one on the `IndexError`, and one on the skipped outputs.
- An API test for the new failure checks that the message reaches the invocation. On `release_26.2` the same invocation doesn't fail.
- Unit tests cover how values are passed down to nested, deeper, empty and unrelated lists, and values that agree or differ within a list.

`subworkflow_map_over_shorter_than_inner_list` expects a flat list, one output per inner element. That is what Galaxy does today, and the test is there for the crash. #23676 would change that shape.

</details>

## Risks

Risks are small and reversible: there is no API, database or workflow format change (a two-way door), but some invocations that used to complete will now fail.

<details><summary>Risk Details</summary>

- Conditional subworkflows mapped over nested lists run and skip different datasets than before. Rerunning an affected workflow gives different results.
- Steps after a skipped nested subworkflow now run, so more jobs actually run.
- Some workflows that completed before fail when the `when` values differ (see above). The failed step's jobs still run in that case, including the ones that used to be skipped.

</details>

<details><summary>Risk Review Advice</summary>

`MatchingCollections.when_values_from` is the part to read closely, along with whether failing is the right choice on a release branch for a step that combines datasets to run and datasets to skip. The alternative is to keep using a value that may belong to another dataset.

</details>

## Context

Fixes the crash that 🔀 #23369 tried to address, without its check of whether two collections come from the same source. How often a step inside a mapped subworkflow should run is a separate question, discussed in 🔀 #23426 and implemented in 🔀 #23676 and its closed `release_26.2` version, 🔀 #24168. This PR takes no side on it. The bugs were found while working on those, not through user reports. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ⚠️ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>7 of 9 items pass (general + workflow-related); 2 wait for a decision.</summary>

- [ ] What does the user see when it fails? The invocation fails with "Cannot tell whether to run or skip this step…", but the step's jobs still run.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They plan a step in a mapped subworkflow and check the `when` value of each execution.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, 6 unit tests in the first commit, and they pass on the base.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [ ] Which existing workflows change behavior (if any)? Those with steps in mapped-over subworkflows. Some that completed now fail, and with an empty inner list the result could be correct before.
- [x] Who hits this in practice and what is the evidence? Authors who run a subworkflow per sample; the evidence is reproductions, no user report was found.
- [x] Were simpler or existing approaches considered? Yes, smaller fixes leave wrong results, and the full redesign changes outputs.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/conditional_subworkflow_map_over_26_2/pr_checklist/). Run via claude-opus-5-6 at high effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
