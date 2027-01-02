Run via Claude Opus 5.6.

# Thermo-nuclear review

## What was acted on

All four, in `cc3a40efb59`. Every input now gets its name from `nameInput`. The test from finding 3 was taken with small changes.

One thing differs from the review: `nameInput` also counts the labels of checked tool steps. The review agreed with leaving them out, but Codex found a case where the form chose a name that it then refused ([codex_review.md](codex_review.md)).

## Verdict

Reviewed `a9f40c57a29` against `origin/release_26.2`. I found no bug in what the form does. The model (`ownName`, and a stored `newName`) is right. The code around it isn't as simple as it could be: names are made in two ways, and one function can do it all. I would make change 1 before the PR, because it also removes two of the three conflicts with #24225 in the form. Changes 2 to 4 are small.

All paths are under `client/src/components/History/`.

## Is there a better model?

**Names computed from the checked inputs: no.** The rules make a name depend on what happened before, not only on what is checked now. Take two inputs, both called T:

| Steps | Checked | Names |
| --- | --- | --- |
| Check A, check B, uncheck A | B | B is `T (2)`, because unchecking renames nothing |
| Check B | B | B is `T` |

The same inputs are checked, with the same own names, but the results differ. Keeping the order of checking doesn't help: it is the same in both rows. So the name has to be stored.

**Without `ownName`: no.** Numbering from the name on the card gives `T (2) (2)` with three inputs called T. What the user calls an input and the label it gets are two facts.

**Storing a number instead of `newName`: no.** The card, the payload, the rename window and #24225 would all have to put the name together themselves.

**One path for all three cases: yes.** See 1.

## Findings

### 1. Names are made in two ways; one function is enough (would change)

`WorkflowExtractionForm.vue:310-325` and `:334-346`.

`nameInput` starts from `ownName` and compares with `selectedInputSteps`. The loop that runs when the form opens does the same job differently: it starts from `newName`, has its own test for "checked input" (without the check for outputs), and passes along a `taken` set that `uniqueInputLabel` changes. For `nameInput`, that change goes to a set that is thrown away.

The only real difference is which inputs to compare with: the ones above it when the form opens, all other checked ones later. Make that the parameter, and `uniqueInputLabel`, `taken` and the second test for "checked input" go away:

```ts
/** Give an input its own name, with a number if one of `others` has that name. The server rejects
 *  equal names. Not computed from the checked inputs, because then checking or unchecking one input
 *  could rename another. */
function nameInput(input: InputStep, others = selectedInputSteps.value.filter((other) => other !== input)) {
    const taken = new Set(others.map((other) => other.newName));
    let name = input.ownName;
    for (let number = 2; taken.has(name); number++) {
        name = `${input.ownName} (${number})`;
    }
    input.newName = name;
}
```

When the form opens, the notebook block can stay as it is on `release_26.2`, with one line after it:

```ts
jobsList.value = rows;
if (fromPageId.value) {
    // Pre-check the producing subgraph rather than the default non-deleted heuristic.
    jobsList.value.forEach((job) => {
        job.checked = job.seeded;
    });
}
selectedInputSteps.value.forEach((input, index, inputs) => nameInput(input, inputs.slice(0, index)));
```

In `onJobSelect` (`:372`), put the block for inputs after the one for tools, unchanged. Its place doesn't matter for the result, but there it doesn't conflict with #24225.

**Checked:** in a copy, with change 2 included, the 50 tests pass, and `vue-tsc`, eslint and prettier report nothing. In a random comparison with the current form (40 forms, half from a notebook, 1000 actions, 187 of them renames), both always had the same names and boxes, and no action changed another input.

**Cost:** opening compares each input with all those above it. With 2000 checked inputs, opening took about 0.4 to 0.5 s longer in Vitest (from 0.6-0.75 s to 1.0-1.2 s). That is an extreme history, so I would accept it.

### 2. `renameInput` checks the same thing three times (small, would change)

`WorkflowExtractionForm.vue:422-436`.

The branch now uses `toRenameInput`, which is already `null` if there are no jobs or no index. The first two errors can only occur when the third would. What is left:

```ts
async function renameInput(newName: string) {
    const input = toRenameInput.value;
    if (!input) {
        throw new Error("Input not found");
    }
    input.ownName = newName;
    nameInput(input);
}
```

With 1 and 2 the form has 623 lines instead of 643, and the change to it is +33 -51 instead of +33 -31.

### 3. Vitest doesn't notice if two of the three rules break (would add one test)

`WorkflowExtractionForm.test.ts:572`.

I broke the form in two ways, and all 50 tests still passed each time:

- Checking an input numbers the other one.
- A rename counts inputs that aren't checked.

`test_challenges_debrief.md` accepts this, because the browser test covers both. I would still add one test: these rules are the whole point of the branch, change 1 and the merge with #24225 both touch them, and the browser test is slow to run while doing that. This one fails for both, and passes with the current form and with change 1:

```ts
it("numbers the input that is checked or renamed, and only against checked ones", async () => {
    vi.mocked(extractWorkflowFromHistory).mockResolvedValue(
        summary([{ ...INPUT_JOB, checked: false }, INPUT_JOB_DUP]),
    );
    const wrapper = await mountForm();
    const names = () => [0, 1].map((index) => inputJobOf(card(wrapper, index)).newName);
    const select = async (index: number) => {
        card(wrapper, index).vm.$emit("select");
        await wrapper.vm.$nextTick();
    };

    await select(0);
    expect(names()).toEqual(["myfile.txt (2)", "myfile.txt"]);

    await select(1);
    await renameInputVia(wrapper, 0, "myfile.txt");
    expect(names()).toEqual(["myfile.txt", "myfile.txt"]);

    await select(1);
    expect(names()).toEqual(["myfile.txt", "myfile.txt (2)"]);
});
```

### 4. The comment on `newName` describes `ownName` (small, would change)

`WorkflowExtraction/types.ts:47-50`.

"Modifiable name" was right when a rename set `newName`. A rename now sets `ownName`, and only `nameInput` sets `newName` after the row is made. Suggested:

```ts
/** What the input is called: after its dataset, or what the user renamed it to. */
ownName: string;
/** Name of the workflow input: `ownName`, with a number if another checked input had that name. */
newName: string;
```

`newName` is a poor name for this, but #24225 uses it too. Rename it after both are merged, if at all.

## What it means for #24225

I merged the form at `a9f40c57a29`, and the version with changes 1 and 2, with `jmchilton/extract_next_followups` (`f65c07955a2`).

| | Conflicts in the form | Where |
| --- | --- | --- |
| Now | 3 | Comment of `selectedInputSteps`, the notebook block, `onJobSelect` |
| With 1 and 2 | 1 | Comment of `selectedInputSteps`; take the one from #24225 |

- **A trap in the merge as it is now:** the moved notebook block merges without a conflict and still says `fromPageId.value`, which #24225 removes. If the conflict below it is settled with this branch's side, opening the form fails. `vue-tsc` would report it. With change 1 the block isn't moved, so this can't happen.
- **After the merge:** with changes 1 and 2 and the comment from #24225, all 59 tests of the form and the card pass, including those of #24225 and the one from 3. `vue-tsc` reports nothing for these files.
- **Cards with copies:** #24225 puts an input and its copies on one card. `nameInput` gives one name per card, so it fits.
- **`navigation.yml`** also conflicts, either way: both add lines in the same place. Keep both.

## Looked at and fine

- **Size:** the form stays far below 1000 lines. A separate module for one function of ten lines isn't worth it.
- **`selectedInputSteps`** earns its place: two users here, a third in #24225.
- **Step labels** share the namespace with input names, but aren't counted when a number is chosen. The form blocks that case and says why. I agree with leaving it.
- **`hasDuplicateStepLabels`** could use `selectedInputSteps`, but not on this branch: the payload still repeats the name for each output, and the server here rejects that. It belongs in #24225.

## How it was checked

In a copy of the commit under `/var/tmp/N/thermo`, removed afterwards. No server was run. The browser test was only read, as of `a9f40c57a29`; the edits being made to it now aren't covered.
