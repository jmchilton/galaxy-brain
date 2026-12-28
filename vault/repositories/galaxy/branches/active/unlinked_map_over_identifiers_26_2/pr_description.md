Fix tool runs that map over unlinked collections and file the outputs under the wrong identifiers.

`cat1` over a list a1, a2, a3 and an unlinked list x1, x2 runs six jobs, one for each pair, and puts the outputs in a `list:list`. On `release_26.2`, only two of the six are where their identifiers say:

| Output element | Before | After |
| --- | --- | --- |
| x1 / a1 | a1 + x1 ✅ | a1 + x1 ✅ |
| x1 / a2 | a1 + x2 ❌ | a2 + x1 ✅ |
| x1 / a3 | a2 + x1 ❌ | a3 + x1 ✅ |
| x2 / a1 | a2 + x2 ❌ | a1 + x2 ✅ |
| x2 / a2 | a3 + x1 ❌ | a2 + x2 ✅ |
| x2 / a3 | a3 + x2 ✅ | a3 + x2 ✅ |

✅ the contents match the identifiers, ❌ they don't.

All six jobs succeed and nothing reports a problem, so whatever runs next on this collection uses the wrong samples. Two unlinked collections have the same problem if the tool doesn't list those inputs in alphabetical order.

With inputs in the nested formats (`input_format: "21.01"`, and `POST /api/jobs`) these runs didn't work at all: they failed with a `DetachedInstanceError`. They now give the same result as the default format.

***Only runs submitted through the API with `"linked": false` are affected.*** Galaxy's tool form has no such option. The "Unlinked" switch in the workflow run form uses other code, and workflow steps always link the collections they map over.

***The output collections keep their type, nesting and identifiers.*** What changes is the order of the jobs, and so which output sits under which identifier. Runs without collections, and runs with only linked ones, keep their job order.

***This doesn't correct collections that already exist.*** The datasets in them are right, but filed under the wrong identifiers.

***A collection combined with a batch of individual datasets, one of them unlinked, still runs only some of the jobs, all with the first dataset, and doesn't say so.*** In the nested formats, most of these requests failed before if the datasets were the unlinked ones; now they run those jobs too. What Galaxy should do here is a separate decision.

<details><summary>What went wrong, and the fix</summary>

The nth job fills the nth element of the output collection. `MatchingCollections.structure` nests that collection as the unlinked inputs, sorted by name, with the linked ones innermost. `build_combos` made the jobs in another order: linked inputs outermost, then the unlinked ones in the tool's order.

`order_multi_input_loops` now puts the loops in the order of the output structure, and `build_combos` runs through them. Both the direct and the tool request path use it.

For the nested formats, `build_combos` also made each combination by deep-copying the one before it, including model objects, which left the copies detached from the database session. It now copies only the request.

</details>

<details><summary>Not fixed here: a collection with a batch of individual datasets</summary>

A list of three and two individually selected datasets, at least one of them unlinked, should be six jobs. Galaxy runs three, because the output collection only has a level for the list.

That is an older problem. If the datasets are unlinked, the default format usually ran a different set of three jobs before, and filed two of the outputs under the wrong identifiers. The outputs of the jobs that run are now filed correctly.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Details</summary>

- `jobs` and `outputs` in the API response come in a different order for these runs. A script that pairs them with its inputs by position, for example to work around this bug, has to change.
- In the nested formats, most requests that combine a collection with a batch of unlinked individual datasets go from an error to an incomplete run (see above).

</details>

<details><summary>Risk Review Advice</summary>

`order_multi_input_loops` and `MatchingCollections.structure` have to agree on the nesting. They are in different modules; the unit tests compare them.

</details>

## Context

Mapping over unlinked collections has been part of the tool API since 2015. 🔀 #6059 proposed a switch for it in the tool form, but was closed without merging. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ⚠️ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/WORKFLOW_RELATED.md)

<details><summary>Eight of nine items pass. The open one is the case this doesn't fix: a collection with a batch of individual datasets.</summary>

- [ ] What does the user see when it fails? Nothing, if a collection is combined with a batch of datasets and either is unlinked: one job per collection element runs, all with the first dataset, and the request succeeds; most nested requests with unlinked datasets gave an error before.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the inputs and order of the resulting jobs, and the API test checks the contents under each identifier.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None: workflow steps only map over linked collections, and "Unlinked" in the run form starts separate invocations through code this doesn't touch.
- [x] Who hits this in practice and what is the evidence? Only API clients that send `linked: false` for a tool, as the tool form never does; reproduced through the API, but no user report found.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: running all unlinked inputs outermost is simpler, but would mislabel an unlinked list with linked datasets, which was right before.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/unlinked_map_over_identifiers_26_2/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

  <details><summary>What they cover</summary>

  `test_map_over_linked_and_unlinked_collections` checks the contents under every identifier, in all three request formats. On `release_26.2` it fails in each of them: on the contents in the default format, and because the run fails in the other two. Unit tests compare the order of the jobs with the identifiers of the output structure, also for unlinked inputs that aren't in alphabetical order.

  </details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
