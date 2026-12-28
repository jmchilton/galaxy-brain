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

  The scheduling behavior is not new: on the base, after the `IndexError`, the child also ran all 3 jobs. New is that workflows that used to complete now get there. In the new API test the child also runs its `cat_list` job after the parent failed. The test checks only the parent, so it passes.

  The message is accurate about the step, but doesn't say when an empty inner list is the reason, as in `[[true, true], [false], []]`.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They plan a step in a mapped subworkflow and check the `when` value of each execution.
  <details>

  Run against the base code, 8 of the 14 tests in `test_map_over.py` fail: 2 on wrong values, 2 because nothing is raised, 4 with `IndexError`. The other 6 are the baseline tests.

  Changing `when_values_from` to accept disagreeing values, to drop the shared-value shortcut, to use only the outer rank, to use only the outermost index, or to treat empty outer values like differing ones each fails at least one unit test. `with_when_values` returning `self` instead of a copy is not caught by unit tests, but `subworkflow_map_over_with_skipped_inner_subworkflow` covers it.

  The three new framework workflows and the new API test pass on the branch and fail on the base for the intended reason:

  - `subworkflow_conditional_map_over_nested_list`: `Output file contains unexpected text 'false'`, a dataset that should be skipped ran.
  - `subworkflow_map_over_shorter_than_inner_list`: `IndexError` at `self.when_values[index]`.
  - `subworkflow_map_over_with_skipped_inner_subworkflow`: `Expected line 'content 1' in output ('null')`, the later step was skipped.
  - `test_conditional_subworkflow_step_combining_run_and_skipped_elements_fails`: `assert 'scheduled' == 'failed'`, the step used the value of the first dataset for the whole inner list.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, 6 unit tests in the first commit, and they pass on the base.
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
  | `list:list`, values agree within each inner list | maps over another, flat list | completes, value of the dataset at that position | value of the inner list at that position, also unrelated. **Fails** if there are more elements than inner lists |
  | `list`, with or without a condition | maps over a longer list | fails, `IndexError` | runs if all values agree, otherwise fails with a message |
  | `list`, values differ | maps over another list, same length or shorter | matched by position | unchanged |
  | any, nested subworkflow skipped | runs after it | skipped too | runs |

  The two rows with another, flat list and the correct result below were checked on the planning code only, the other rows through the API or a framework workflow. For example, with `[[true, true], [false, false]]` and an unrelated list of two datasets, the base runs both and the branch runs the first and skips the second.

  - **Correct before, fails now**: for `[[true], [false, false], []]` the base gives the inner lists true, false, false. The branch rejects it because of the empty list. If every value is the same, an empty inner list is fine.
  - **Pick Value steps** ignore the inherited `when` value, but plan their mapping through the same code, so they fail in the same cases.
  - **Still wrong after this**: an unrelated collection is matched by position whenever its positions lead to one value each. The docstring of `when_values_from` and the commit message say so.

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
