Fix how workflow extraction numbers inputs and outputs with the same name - an input got a "(2)" because of an input that isn't used, and starred outputs got none, which blocked the form.

Upload a file as `Table`, notice that it's the wrong one, delete it, and upload the right one as `Table`. Run a tool on it and choose **Extract Workflow**:

| The form shows | Before | Now |
| --- | --- | --- |
| The deleted dataset, not checked | ☐ Table | ☐ Table |
| The dataset that was used | ☑ Table **(2)** | ☑ Table |

The workflow has only one input, so the number makes no sense there. Renaming it back to `Table` didn't help: Galaxy said "Input renamed", and it was still called `Table (2)`. An input that a notebook doesn't use has the same effect.

![The form now: the deleted Table isn't checked, and the one that is used is called Table](screenshots/deleted_input_same_name_cards.png)

Starred outputs had the opposite problem. Run a tool twice on one dataset, for example to take two random samples of its lines, and star both results:

| | Before | Now |
| --- | --- | --- |
| Labels | Select random lines on dataset 1<br>Select random lines on dataset 1 | Select random lines on dataset 1<br>Select random lines on dataset 1 **(2)** |
| **Create Workflow** | ❌ disabled: "Exposed output labels must be unique" | ✅ works |

## What changes

***An input gets a number only if another checked input, or the label of a checked step, has its name. A starred output gets one only if another starred output has its label.*** The number goes to the one that was just checked or starred, or to the input that was just renamed. No other name changes.

| The user | Before | Now |
| --- | --- | --- |
| renames an input to a name that is taken | It gets a number, and the form says only "Input renamed" | The form also says why it has a number |
| stars an output and its copy in the history | The form is blocked | The star moves to the copy. Both are the same output of the workflow |
| stars a mapped output, and an element of it that was copied into the history | The server refuses the workflow | Only the whole collection can be starred |

***A label that the user types for an output or a step is still refused if it is taken.*** Names of inputs get a number, as before. There is one exception, under "Less common cases".

***Only the form changes, not the server or the API.*** Workflows that were already extracted keep their names.

<details><summary>Less common cases</summary>

- **Unchecking an input renames nothing.** If the other one is `Table (2)`, it stays so until it is renamed, or unchecked and checked again.
- **The exception: a typed output label can get a number** if its star is removed and set again, or if it was typed while its step wasn't checked. The form then chooses again. The result is valid and can be seen.
- **Long names** are cut to make room for the number, as the server accepts 255 characters.
- **Two files from one upload** still block the form, and a double quote in a name is still refused by the server. Both are older and have other causes.

</details>

<details><summary>How it works</summary>

- **Two names for each:** the form keeps what an input or output is called (`ownName`, `ownLabel`) apart from the name it sends, which can have a number (`newName`, `label`).
- **When a name is chosen:** when the form opens, and when something is checked, starred or renamed. `nameInput` and `labelOutput` in `WorkflowExtractionForm.vue` compare one input or output with the others that count.
- **Rules for text:** `labels.ts` copies those of the server, with tests of its own.
- **One star for an output and its copies:** `starOutput` in `types.ts`. Without it, the numbers would make the labels different, the form would allow them, and the server would refuse two labels for one output.

</details>

## Merge Forward Advice

We don't predict any conflicts with `dev`. A trial merge had none. ***This PR doesn't need #24225 and can go in first.***

***It conflicts with 🔀 #24225, a draft of mine that changes the same form. Two problems don't show up as conflicts:***

- **Locked stars.** #24225 locks the star of an output that the notebook's report uses, but not its copies. With this branch, starring a copy takes the star away from the locked output. ***No conflict and no failing test shows this.*** The copies have to be locked too, see below.
- **`exposeOutput(output)`** in `onJobSelect` needs the job too: `exposeOutput(job, output)`. The type check reports it, and one of the tests of #24225.

<details><summary>How to merge with #24225</summary>

Tried with `f65c07955a2`. Resolved like this, the 72 tests of the form, its card and `labels.ts` pass. One of them is new, for the lock.

| Where | What to do |
| --- | --- |
| `types.ts` | Keep `ownLabel` and `label` from this branch, and `referenced_by_report` from #24225. Drop the line there that sets `label` |
| Form, `selectedInputSteps` | The code is the same. Take the comment of #24225 |
| Form, when it opens | Keep this branch's, with `props.fromPageId` in place of `fromPageId.value` |
| Form, `exposeOutput` | Keep this branch's |
| Form's test | Keep the tests of both. Those of this branch that open a notebook need `mountForm("history-1", "page-1")`. `SEEDED_MAPPED_TOOL_JOB` needs `MAPPED_OUTPUT` with `referenced_by_report: true` |

To lock the copies, add this to `types.ts`. Use it in place of `output.referenced_by_report` in `onOutputToggle`, and in the card for `:disabled` and `reportLockTitle`:

```ts
/** The notebook report uses this output or a copy of it, so its star stays where it is. */
export function isStarLocked(outputs: ExtractionOutput[], output: ExtractionOutput): boolean {
    return outputs.some((other) => other.referenced_by_report && other.output_name === output.output_name);
}
```

It needs a test: star the copy of a locked output, and check that the star stays. After the merge, `starOnce` may not be needed, because the server of #24225 stars only one of the copies. If you remove it, remove its two tests too.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door). The numbers are new in 26.2, which isn't released yet.

<details><summary>Risk Details</summary>

- **Names in new workflows:** some inputs lose a number, and some starred outputs get one. A script that uses the API isn't affected, because the form chooses the names.
- **Rules in two places:** `labels.ts` has to match the server. If the server's rules change, the form could allow a label that is then refused.

</details>

<details><summary>Risk Review Advice</summary>

Please look at who gets the number: the input that was just checked, and not the lower one in the list. The other way would rename an input that the user didn't touch.

Another choice is that a typed output label is refused, while a typed input name gets a number. It was like this before, and could be made the same later.

</details>

## Context

Builds on 🔀 #22853, which added the numbers and the check for equal output labels. Conflicts with the draft 🔀 #24225, see above. Alternative kept on 🌿[extraction_unticked_input_names_26_2_alt_original_scope](https://github.com/jmchilton/galaxy/tree/extraction_unticked_input_names_26_2_alt_original_scope) - names of inputs only, without the starred outputs and the message after a rename. Found while repeating the steps of a [Galaxy field guide](https://github.com/jmchilton/galaxy-field-guides) in which a download failed and was deleted. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

The first four ran before the last change, which is about mapped steps. That change came out of a review of its own, and was tested with a Galaxy server.

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep the scope as it is, after one expansion.</summary>

It is one topic: names that the form chooses and then refuses. The first version changed only inputs. Starred outputs and the message after a rename were added. The report also says how to split it into two PRs, and why typed output labels are left out.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/extraction_unticked_input_names_26_2/scope_evaluation/). Run via Claude Opus 5.6.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Four of five proposals done. The fifth is for the merge with #24225.</summary>

Labels are cleaned up once, one function has the rule for stars, and the rules for text moved to `labels.ts` with their own tests. The fifth is the locked star in the merge advice above.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/extraction_unticked_input_names_26_2/thermo_nuclear_review/). Run via Claude Opus 5.6.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Each new test of the form covers something that no other client test does.</summary>

The form was broken in 14 ways, one at a time, and each time a test failed. That also showed a notebook test that didn't catch the mistake it was written for. It was corrected. With the form of `release_26.2`, 12 of the 63 client tests fail.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/extraction_unticked_input_names_26_2/test_challenges_debrief/). Run via Claude Opus 5.6.

</details>

### ✅ Second Frontier Model Review

<details><summary>Six findings, five fixed.</summary>

Among them: a label that was typed got lost when the star moved to a copy, and the star could stay on a deleted output. Not changed: a rare control character that Python counts as a space and JavaScript doesn't.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/extraction_unticked_input_names_26_2/codex_review/). Run via gpt-6.2-sol at high effort.

</details>

### ➖ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>No refactoring was split off.</summary>

Two small ones could come first: helpers of the tests, and collecting what is selected in one place. Their only use is in this fix.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/extraction_unticked_input_names_26_2/baseline_refactor/). Run via Claude Opus 5.6.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All 9 items pass.</summary>

- [x] What does the user see when it fails? Without this fix, an input called `Table` becomes `Table (2)` with no visible reason, and starring two outputs with the same name disables **Create Workflow**.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check, unchecked, star and rename things in the form, then look at the names it shows or sends.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, there is one, in the first commit.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Only the form that makes a new workflow from a history changes, not saved workflows or the server.
- [x] Who hits this in practice and what is the evidence? Someone who deletes a failed upload, uploads the file again under the same name, and extracts a workflow. It was seen once, when the steps of a Galaxy field guide were replayed on 26.2.rc1.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, three. Each leaves part of the problem, or renames something the user didn't touch.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/extraction_unticked_input_names_26_2/pr_checklist/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>What the tests cover</summary>

- **Two browser tests** on a real history, up to the names in the saved workflow: a deleted input with the same name, and the starred outputs of two runs of a tool.
- **Client tests of the form:** checking, unchecking, renaming and starring in different orders, from a history and from a notebook. Also copies, mapped steps, and labels that the user types.
- **Tests of `labels.ts`:** long names, spaces and emoji.

</details>

- [x] Instructions for manual testing are as follows:

<details><summary>Manual testing</summary>

1. In a new history, paste a few lines as a dataset called `Table`. Wait until it is green, then delete it.
2. Paste other lines as a second dataset, also called `Table`.
3. Run **Select random lines** on the second one, twice.
4. Choose **Extract Workflow** in the history menu. The checked input is called `Table`. Without the fix, it is `Table (2)`.
5. Check the deleted one too. It becomes `Table (2)`, and the other one stays `Table`. Uncheck it again.
6. Star both outputs. The second label ends in `(2)`. Click its pencil to see all of it.
7. Give the workflow a name and click **Create Workflow**. Without the fix, the button is disabled.

</details>

## License

- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
