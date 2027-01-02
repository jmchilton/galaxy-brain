Run via Claude Opus 5.6.

**Recommendation: expand, modestly.** Keep everything as implemented and add two things to the same form:

1. **Number the labels of starred outputs.** When an output gets its star, or has it when the form opens, and its label is taken by another starred output, add a number, as for inputs. Today two runs of one tool on the same data can have outputs with the same suggested label. Starring both disables **Create Workflow**, although the user typed neither label.
2. **Say when a rename adds a number.** Today the form only says "Input renamed".

The rule behind both: **the form never chooses a name that it then refuses, and says so when it changes one the user typed.** A label the user types is still refused with a message if it is taken, for outputs and for steps. Step labels need no change.

Judged at `cc3a40efb59`. The form is about 53 lines added and 48 removed for both (from a trial), plus about three Vitest tests and one changed test.

## Possible Decompositions

The branch is +164 −60 in five files. These are options, not recommendations.

| PR | Contents | Order |
| --- | --- | --- |
| A. Refactor | `97bb327d3ee`: `selectedInputSteps`. #24225 has the same code | First, or dropped if #24225 lands first |
| B. Input names | The form, `types.ts` and the Vitest tests | After A |
| C. Browser test | `test_workflow_extraction.py`, `navigation.yml` | With B or after it |
| D. Output labels, if expanded | `exposedOutputs`, `labelOutput` and their tests | After B, because it shares the numbering function |
| E. Message after a rename, if expanded | About three lines and a test | After B |

A to C are small enough for one PR. D could also wait until #24225 is merged, which avoids one conflict.

## Scopes considered

### As implemented

An input gets a number only if another checked input, or the label of a checked step, has its name. It is named again when it is checked or renamed.

| Pros | Cons |
| --- | --- |
| - Fixes all three cases in the prepared issue<br>- One function names every input<br>- Reviewed three times, with no open bug | - Starred outputs have the same kind of problem, and there it blocks the extraction<br>- "Input renamed" can still be untrue |

### Expand: number the labels of starred outputs (recommended)

Starring an output makes its label unique among the starred ones. Outputs that a notebook stars when the form opens are treated the same.

| Pros | Cons |
| --- | --- |
| - A real block: **Create Workflow** is disabled until the user finds and renames one of the outputs<br>- The message, "Exposed output labels must be unique", doesn't say which outputs<br>- From a notebook the form can open blocked, before the user has done anything<br>- New in 26.2, like the input numbers<br>- The server already numbers the labels it makes itself for the report (`_generate_label`)<br>- Three functions that each walk the outputs become one list | - One more small conflict with #24225, in `onOutputToggle`<br>- One existing test changes, because it expects the block after two stars<br>- The issue and the title speak only of inputs |

<details>

**Is it real?**

- **Run in Vitest, at `cc3a40efb59`:** two tool steps with outputs of the same suggested name. Both ways gave a disabled button and "Exposed output labels must be unique": starring both, and opening from a notebook that stars both.
- **Read, not run on a server:** the suggested label is normally the dataset's name without its extension (`_apply_chain` in `workflow_extraction_naming.py`). Two runs of a tool on the same dataset with other settings, such as two filters, give two datasets with one name. A browser or API check of this should come with the change.

**What it needs**

- One list of starred outputs of checked steps, `exposedOutputs`. `selectedOutputLabels`, `hasUnnamedSelectedOutputs` and `hasDuplicateOutputLabels` can all use it.
- The loop in `nameInput` as a function of its own, used for both.
- Labels compared as the server compares them: trimmed, spaces collapsed, cut at 255 characters. Shorten a very long label before adding the number, or the server cuts the number off again. The trial didn't do this.
- `renameOutput` stays as it is. A typed label that is taken is still refused, and the three existing tests of that rule keep their purpose. The one that stars two outputs and expects the block should rename one to the other's label first.

**Trial:** in a copy of the client, since deleted. Both cases above then gave "… (2)" and an enabled button. Of the existing tests only the one named above failed because of it. One other fails in such a copy with the unchanged form too. `vue-tsc` ran out of memory, so the types aren't checked.

**With #24225**

- It moves the code that stars an output to `exposeOutput` and calls that again when a step is checked again. The labelling belongs in there after the merge, and then covers that case too.
- It locks the stars of outputs the report uses. Two of those with one label could then only be fixed by renaming. It doesn't number them, so this isn't work it already contains.
- Merging the form from both branches gave three conflicts with this change and two without.

</details>

### Expand: say when a rename adds a number (recommended)

After a rename that gets a number, the form also says so, for example: "Another input or step is called Table, so this input is called Table (2)".

| Pros | Cons |
| --- | --- |
| - The prepared issue complains about this message<br>- It still happens: rename `Table (2)` to `Table` while the other is checked, and nothing changes but the form says "Input renamed"<br>- In a long list, the input that has the name may be out of sight<br>- About three lines in `renameInput` | - Two messages appear, because `RenameModal` always shows its own<br>- Rarer than before, now that unchecked inputs don't count |

<details>

Do it in the form. `RenameModal` is also used for histories, pages and workflows, where a name is never changed, so it needs no new option for this.

Refusing the rename instead would be one message, but it reverses a choice that has a test ("re-uniquifies when an input is renamed into a collision").

</details>

### The same rule for step labels (not recommended)

Number a step label that is taken, or an output label the user typed, instead of refusing it.

| Pros | Cons |
| --- | --- |
| - Inputs, outputs and steps would all behave the same after a rename | - Steps start without a label, so every clash comes from something the user typed<br>- The form explains it at once, and the fix is in the same place<br>- Refusing was chosen on purpose, and has tests |

A typed step label can also clash when its step is unchecked and checked again. The form refuses that too, with the same message. It is rare, and the user knows the label.

### Drop a number when its reason is unchecked (not recommended)

Two files called Table are both checked. Uncheck the first, and `Table (2)` would become `Table`.

| Pros | Cons |
| --- | --- |
| - The workflow has one input, and its number has no visible reason: the complaint of the issue, by another route<br>- A few lines, now that `ownName` exists | - Changes an input the user didn't touch<br>- Unchecking and checking the first one would swap the two names, and then the wrong file has the plain name<br>- Renaming now works, so the user can fix it in one step<br>- The proposal and two reviews chose the opposite |

This is the closest call. If John wants it, it is a change of rule, not a repair.

### Folding it into #24225 (not a question, for the relation only)

Settled: this stays a separate branch. #24225 changes what a card is, with one card for each original and its copies. This branch changes what a card is called.

| Shared | After both are merged |
| --- | --- |
| `selectedInputSteps` is the same in both | Keep the comment from #24225 |
| The code that runs when the form opens | Keep this branch's, with `props.fromPageId` |
| `navigation.yml` | Keep the lines of both |

Left to #24225: cards with two outputs, names with quotes or line breaks, and locked stars.

### Contract: only name the checked inputs first (not recommended)

The smaller alternative in the prepared issue. The form opens with the right names, but still counts unchecked inputs in a rename.

| Pros | Cons |
| --- | --- |
| - A few lines, without `ownName` | - Fixes one of the three cases<br>- Renaming still does nothing in the other two |

## Also looked at

- **Names of 255 characters.** A number makes them too long for the server. That needs two inputs with the same very long name, so it isn't worth code for inputs.
- **Numbering on the server instead of refusing.** It would change the API, and the form would no longer show what will be created.
