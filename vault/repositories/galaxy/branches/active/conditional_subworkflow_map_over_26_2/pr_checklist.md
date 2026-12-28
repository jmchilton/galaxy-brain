Run via claude-opus-5-6 at high effort.

## General

- [ ] What does the user see when it fails? The invocation fails with "Cannot tell whether to run or skip this step…", but the step then runs anyway, for every element.
  <details>

  The parent invocation is `failed`, with `reason: unexpected_failure`, the message in `details` and the step's id. The client shows it as "an unexpected failure occurred at <step>: '…'" (`InvocationMessage.vue`). Before, the crashes had `details: null`.

  **The step still runs.** Only the parent is marked failed. The child invocation stays `new`, so the scheduling monitor picks it up on its own, without the parent's mapping or `when` values. In the API runs on the branch:

  | `when` values | Child invocation after the parent failed |
  |---|---|
  | `[[true, false], [true]]`, step takes the inner lists | 2 `cat_list` jobs, neither skipped. The base skipped the second |
  | `[[true, true], [false], []]`, step takes the inner lists | 3 `cat_list` jobs, all ran. The base skipped the third |
  | `[true, false]`, step maps over 3 other datasets | 3 `cat1` jobs, none skipped |

  The scheduling behavior is not new: on the base, after the `IndexError`, the child also ran all 3 jobs. New is that workflows that used to complete now get there. The API test checks only the parent invocation, so it doesn't show this.

  **The message can be wrong.** With `[[true, true], [false], []]` the step doesn't combine differing values or use another collection, but gets this message, because the empty inner list has no `when` value. The message also says using "a different collection" is rejected, while one of the same length or shorter is accepted and matched by position.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They plan a step in a mapped subworkflow and check the `when` value of each execution.
  <details>

  Run against the base code (with a stand-in for the new `WhenValues` alias), 7 of the 11 tests in `test_map_over.py` fail: 2 on wrong values, 1 because nothing is raised, 4 with `IndexError`. The other 4 pass, see the baseline item.

  Changing `when_values_from` to accept disagreeing values, to drop the shared-value shortcut, to use only the outer rank, or to use only the outermost index each fails at least one unit test.

  Two changes are not caught by unit tests: `with_when_values` returning `self` instead of a copy, which `subworkflow_map_over_with_skipped_inner_subworkflow` covers, and treating empty outer `when` values like differing ones, which nothing here covers.

  The three new framework workflows fail on the base for the intended reason:

  - `subworkflow_conditional_map_over_nested_list`: `Output file contains unexpected text 'false'`, a dataset that should be skipped ran.
  - `subworkflow_map_over_shorter_than_inner_list`: `IndexError` at `self.when_values[index]`.
  - `subworkflow_map_over_with_skipped_inner_subworkflow`: `Expected line 'content 1' in output ('null')`, the later step was skipped.

  The new API test was not run on the base. The same shape completed there without a message, so its first assertion should fail.

  </details>
- [ ] Are baseline tests in their own leading commits (if applicable)? No, 4 unit tests that also pass on the base are in the first fix commit.
  <details>

  `test_nested_collection_in_empty_subworkflow_map_over_has_no_slices`, `test_unmapped_collection_in_empty_subworkflow_map_over_is_not_mapped_over`, `test_when_value_covers_every_deeper_element` and `test_when_value_of_element_that_is_an_empty_list`. The first two are about empty collections and not about `when`.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

## Workflow-related

- [ ] Which existing workflows change behavior (if any)? Those with steps in mapped-over subworkflows, listed below. Some that completed now fail, and at least one shape had correct results before.
  <details>

  | Subworkflow mapped over | Step inside | `release_26.2` | Branch |
  |---|---|---|---|
  | `list:list`, values differ | runs per dataset | wrong datasets run or are skipped | each follows its own value |
  | `list:list`, values agree within each inner list | takes the inner lists | wrong lists run or are skipped | each follows its own value |
  | `list:list`, values differ within an inner list | takes the inner lists | completes, wrong value | **fails** |
  | `list:list` with an empty inner list, values differ between lists | takes the inner lists | completes | **fails** |
  | `list:list`, values differ within an inner list | maps over another, flat list | completes, unrelated value | **fails** |
  | `list`, with or without a condition | maps over a longer list | fails, `IndexError` | runs if all values agree, otherwise fails with a message |
  | `list`, values differ | maps over another list, same length or shorter | matched by position | unchanged |
  | any, nested subworkflow skipped | runs after it | skipped too | runs |

  The flat-list row and the correct result below were checked on the planning code only, the other rows through the API or a framework workflow.

  - **Correct before, fails now**: for `[[true], [false, false], []]` the base gives the inner lists true, false, false. The branch rejects it because of the empty list. If every value is the same, an empty inner list is fine.
  - **Pick Value steps** ignore the inherited `when` value, but plan their mapping through the same code, so they fail in the same cases.
  - **Still wrong after this**: the unchanged row. The commit message says the step fails "instead of using an unrelated value", which is not true for it. The docstring of `when_values_from` does say so.

  Subworkflows that aren't mapped over, and conditions with one value for all elements, don't change apart from the fixed crash and the fixed skipping.

  </details>
- [x] Who hits this in practice and what is the evidence? Authors who run a subworkflow per sample; the evidence is reproductions, no user report was found.
  <details>

  - The crash with a longer list was run into while testing subworkflow mapping, and is described in [#23369](https://github.com/galaxyproject/galaxy/pull/23369). It needs no condition: two samples and three reference files are enough, the example [#24168](https://github.com/galaxyproject/galaxy/pull/24168) uses.
  - A few searches of Galaxy's issues found no report of any of these bugs. Wrong datasets being skipped gives no error, so users may not notice.
  - In a local IWC checkout, 10 of 134 `.ga` workflows have a conditional subworkflow, 23 steps in all. Most conditions come from a workflow parameter or from testing a whole collection, so one value for all elements. None was shown to be affected.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, smaller fixes leave wrong results, and the full redesign changes outputs.
  <details>

  - **Drop the values when all are `None`** (part of #23369): fixes only the crash without a condition.
  - **Follow where a collection came from** ([#23369](https://github.com/galaxyproject/galaxy/pull/23369)): rejects unrelated collections of any length, but doesn't fix the lookup by outermost list. It was closed in favor of a smaller fix. The review objected that `when` values belong to the jobs a step produces, not to a collection. Here they are one per execution, in order.
  - **Run every step once per subworkflow execution** ([#23676](https://github.com/galaxyproject/galaxy/pull/23676), open for `dev`; [#24168](https://github.com/galaxyproject/galaxy/pull/24168) for `release_26.2`, closed): gives the rejected cases a meaning, but adds jobs and a collection level to existing workflows' outputs. That is too much for a bug fix on a release branch.

  </details>
