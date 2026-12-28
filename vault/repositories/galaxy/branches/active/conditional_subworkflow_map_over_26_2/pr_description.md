Fix conditional subworkflows mapped over nested lists, which ran for datasets whose `when` value was false and skipped datasets whose value was true.

Take a subworkflow with one step, a copy, and `when: $(inputs.should_run)`. Map it over two lists of two datasets:

| Dataset | `should_run` | On `release_26.2` | With this PR |
|---|---|---|---|
| `outer1/run` | true | copied | copied |
| `outer1/skip` | false | ❌ copied | skipped |
| `outer2/skip` | false | skipped | skipped |
| `outer2/run` | true | ❌ **skipped** | copied |

The invocation finishes without an error, so nothing tells the user that a result is missing and another one shouldn't be there. This is the new framework workflow `subworkflow_conditional_map_over_nested_list`.

The subworkflow evaluates `when` four times and gets four values, one per execution. The steps inside then looked them up by the index of the outer list, so both datasets of `outer1` got the first value and both datasets of `outer2` got the second. Two more bugs come from the same handling of these values:

| Workflow | On `release_26.2` | With this PR |
|---|---|---|
| A subworkflow is mapped over 2 datasets, and a step inside maps over a different list of 3. There is no `when` anywhere. | ❌ fails with "an unexpected failure occurred" (`IndexError` in the log) | runs |
| A mapped subworkflow contains a nested subworkflow whose `when` is false, and other steps after it | ❌ the later steps are skipped too | only the nested subworkflow is skipped |

***This doesn't change which collections a step maps over or the shape of any output. It only changes which executions run and which are skipped, and it stops the crash.***

## Some workflows now fail instead of using the wrong value

One case has no right answer: the `when` values differ, and a step inside takes a whole inner list at once. If the list holds one dataset to run and one to skip, should the step run? Galaxy picked a value that belonged to some other dataset. The invocation now fails, and the message names the step:

> Cannot tell whether to run or skip this step. The 'when' condition of the subworkflow it is in is true for some elements of the mapped-over collection and false for others, but this step takes a whole inner collection at once or uses a different collection.

***A workflow like this that completed before can now fail.*** When all the values that apply to an inner list are the same, the step follows them as you'd expect. The exception is an empty inner list. It has no value of its own, so if the values elsewhere differ, the invocation fails.

***One case still isn't right.*** If the `when` values differ and a step inside maps over an unrelated list that isn't longer than the outer one, its elements are still paired with the values by position, as before. If that list is longer, the invocation now fails with the message above instead of an `IndexError`.

<details><summary>How it works, and the tests</summary>

**First commit: one value per execution**
- The values move from the structure trees to `MatchingCollections`. They are kept in the order `walk_collections` visits the executions, so each one belongs to a job the step produces, not to a collection.
- `when_values_from` passes them to the steps of the subworkflow. An execution's coordinate, such as `(1, 0)`, starts with the coordinate of the subworkflow execution it belongs to. If that doesn't lead to a single value, it raises the message above.
- An unconditional subworkflow also records a value per execution, all `None`. A step inside with a longer list ran off the end of those. Now values that are all the same apply to every execution, whatever the step maps over.
- `ToolModule.execute` loses an inner `if when_value is not False:`. The `if` around it already checks that.

**Second commit: no sharing between steps**
- A step without mapped inputs of its own uses the subworkflow's `MatchingCollections` object itself. A nested subworkflow wrote its `when` values onto it, and every later step read them. It now sets them on a copy.

**Tests**
- Three framework workflows, one for each bug. All three fail on `release_26.2`: one on the wrong contents, one on the `IndexError`, and one on the skipped outputs.
- An API test for the new failure checks that the message reaches the invocation. On `release_26.2` that invocation doesn't fail.
- Unit tests cover how values are passed down: nested, deeper, empty and unrelated lists, and values that agree or differ within a list.

`subworkflow_map_over_shorter_than_inner_list` expects a flat list, one output per inner element. That is what Galaxy does today, and the test is there for the crash. #23676 would change that shape, and this PR doesn't argue for either one.

</details>

## Risks

Risks are small and reversible: there is no API, database or workflow format change (a two-way door), but some invocations that used to complete will now fail.

<details><summary>Risk Details</summary>

- Conditional subworkflows mapped over nested lists run and skip different datasets than before. Rerunning an affected workflow gives different results.
- Steps after a skipped nested subworkflow now run, so such workflows create more jobs.
- Workflows that take a whole inner list inside a conditional mapped subworkflow fail when the `when` values within that list differ, or when the list is empty and the values elsewhere differ.

</details>

<details><summary>Risk Review Advice</summary>

`MatchingCollections.when_values_from` is the part to read closely, along with whether failing is the right choice on a release branch for a step that combines datasets to run and datasets to skip. The alternative is to keep using a value that belongs to another dataset.

</details>

## Context

Fixes the crash that 🔀 #23369 tried to address, without its rule about which collections correspond. What a step inside a mapped subworkflow should map over is a separate question, discussed in 🔀 #23426 and implemented in 🔀 #23676. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

CHECKLIST_GOES_HERE

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
