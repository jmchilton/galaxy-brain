Run via Claude Opus 5.6.

# Review of the implementation

## What was acted on

Findings 1 and 4: the test now says which input gets the number, and the other test has a clearer name.

Not acted on:

- **2, a number that equals a step label:** the form already blocks that and says why.
- **3, a card with two outputs:** another problem (finding 9, row O), which #24225 seems to cover.

## Verdict

Reviewed `aa6b703a28e` against `origin/release_26.2`. No bug found in the changed code, and nothing blocks. One test could be stricter (1). The rest is optional or not from this branch.

## Findings

### 1. No Vitest test fails if the wrong input gets the number (small, would change)

`client/src/components/History/WorkflowExtractionForm.test.ts:580`, "keeps the names of checked inputs apart when a deleted input is checked too".

It compares the two names as a set, so it doesn't say which input is numbered. That was right for a baseline test, because the old code numbered the other one. Now the choice is deliberate. I changed a copy of the form so that checking an input numbers the one that was checked already: all 53 tests still passed. Only the browser test would notice.

Suggested, in the commit with the fix: `expect(names).toEqual(["myfile.txt (2)", "myfile.txt"])`.

### 2. The new number can be the same as a step label (rare, wouldn't change)

`client/src/components/History/WorkflowExtractionForm.vue:322`, `nameInput`.

It looks only at other inputs, but step labels share the namespace. With ☐ T, ☑ T and a tool step labelled `T (2)`, checking the first T names it `T (2)`. **Create Workflow** is then disabled, with "Step labels must be unique and distinct from input names".

This fits how the form treats step labels: it blocks and explains, and never numbers around them. Nothing wrong is sent, and a rename solves it. Adding the step labels to `others` would also silently number an input that is renamed to a step label, which is a different rule.

### 3. A card with two outputs can't be submitted (not from this branch, leave to #24225)

`client/src/components/History/WorkflowExtractionForm.vue:189` and `:289`.

`selectedInputs` repeats the card's name for each output, so `hasDuplicateStepLabels` sees a duplicate, and renaming doesn't help. Ran: one checked input card with two outputs disables the button. `release_26.2` has the same code. Draft PR #24225 compares one name per card, using the same `selectedInputSteps`.

### 4. The title of one test says the opposite of what it checks (nit, optional)

`client/src/components/History/WorkflowExtractionForm.test.ts:606`, "numbers an input from its own name each time it is checked". It expects *no* number. "Drops an input's number when its own name is free again" would be clearer. The test itself is worth keeping: it is the only one for `ownName`.

## Checked and fine

- **Order of actions.** The names of checked inputs start out different, and only checking and renaming can change one. Both compare it with all other checked inputs. Unchecking only removes a name. A random test on a copy of the form (25 forms, 25 actions each, 4 inputs, names such as `T`, `T (2)` and `T (2) (2)`) never gave two checked inputs one name.
- **Unexpected names.** Unchecking and checking a lone input keeps its plain name. A renamed input keeps its new name when it is unchecked and checked. An input keeps its number after the other one is unchecked, as the proposal says, and can then be renamed.
- **Notebook.** Setting the boxes before the names gives the same boxes as before. Inputs from other histories come last and are seeded, so they are named like the rest.
- **Inputs without outputs.** The loop that runs when the form opens counts them and `selectedInputSteps` doesn't. It makes no difference: the server builds each row from at least one dataset, and would leave an empty one unchecked.
- **Comparing with `other !== input`.** Both sides are the same Vue proxy. Without that filter, "re-uniquifies when an input is renamed into a collision" fails.
- **Server.** `_validate_extraction_labels` compares raw names, as the form does, and rejects duplicates.
- **Browser test** (read, not run). It should hold under both drivers:
  - `:has()` is already used in `navigation.yml`, and the selectors stay inside the input's card, so the history panel can't match.
  - Names and boxes are checked with retries, and the box is clicked by script, as in the other tests.
  - The modal is handled as for steps and outputs. Clicking the pencil normally is fine: toasts appear at the bottom right, and a blocked click is retried.
  - It is the only test with a really deleted dataset, and it goes on to the saved workflow.
- **Comments.** They give reasons or define a term. None needs to go.
- **Settled choices.** A separate branch and numbering the input just checked both look right. The overlap with #24225 is small: the same `selectedInputSteps`, with a different comment, and the lines around `fromPageId`.

## How it was checked

The branch's Vitest file passes (53 tests). The extra tests and changes ran in a copy of `client/` under `/var/tmp/N/review`; the worktree is unchanged. `probe.txt` there has the extra tests.
