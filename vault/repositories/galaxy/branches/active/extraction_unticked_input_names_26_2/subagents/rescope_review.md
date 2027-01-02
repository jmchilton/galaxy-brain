Run via Claude Opus 5.6.

# Review after the scope was expanded

## What was acted on

- **1, an output and its copy:** fixed. Only one of them can have a star, both by hand and from a notebook. Two tests.
- **2, half an emoji:** fixed, and the test of long labels uses one.
- **4, comments:** both reworded.

Not acted on:

- **3, "Input renamed" when the name stays as it was:** the message before it explains it, and the rename window is shared.

## Verdict

Reviewed `92cbdddba5a` against `origin/release_26.2`, mainly the two commits after `23ce13063ee`. The numbering works, and the form no longer chooses a label that it then refuses. One case got worse and should be fixed: an output and its copy in the same history (1). The rest is small.

## Findings

### 1. An output and its copy get two labels, and the server refuses them (would change)

`client/src/components/History/WorkflowExtractionForm.vue:316` (`labelOutput`), `:338` and `:392`.

When an output was copied within its history, the tool's card lists both the output and the copy, with the same `output_name`. For the server they are one workflow output.

- **Before:** two stars gave equal labels. **Create Workflow** was disabled with "Exposed output labels must be unique", and removing one star solved it.
- **Now:** the labels are "X" and "X (2)", and the button is enabled. The server then answers with a 400, "output_labels contains duplicate hda id 123", with an id from the database that means nothing to the user.
- **From a notebook it needs no click.** `_extraction_row` in `lib/galaxy/managers/workflow_extraction_summary.py` compares originals, so it stars the copy too.

Ran in Vitest: the old form is blocked, the new one sends both labels. The server's part is read, not run: `_validate_extract_by_ids_payload` in `services/workflows.py:614` turns both ids into the original's.

**Suggested:** allow one star for each `output_name` in a card. Keep the first when the form opens, and let starring one remove the star of the other. #24225 stars only one of them from a notebook, but starring both by hand still fails there.

### 2. Cutting a long label can split an emoji (very rare, would change if it stays one line)

`WorkflowExtractionForm.vue:265` (`normalizeOutputLabel`) and `:301` (`uniqueName`).

JavaScript counts an emoji as two characters and Python as one. Until now the cut text was only compared. Now it is the label that is sent. Ran: a label of 254 letters and an emoji is sent with half an emoji. Pydantic accepts that, but the text can't be stored as UTF-8 (tried with SQLite), so the request would probably end in a server error. Before, the same label was sent whole.

**Suggested:** cut with `Array.from(text).slice(0, n).join("")`, in both places.

### 3. "Input renamed" can still be untrue (optional)

`WorkflowExtractionForm.vue:430`.

The two messages are "Another input or step is called "Table", so this input is called "Table (2)"." and then "Input renamed". They read well together if the name changed. If `Table (2)` is renamed to `Table` and stays `Table (2)`, the second one is wrong, but the first explains what happened. I'd leave it, because `RenameModal` is shared.

Both disappear after 3 seconds, which is short for the longer one. A longer `duration` needs `Toast.addToast`.

### 4. Two comments (nit, optional)

- `:41`, "Longest … that the backend accepts": true for input names and step labels. Longer output labels are accepted and cut.
- `:306`, "The results of the next two are stored": depends on the order of the functions. "Names and labels are stored, not computed: …" wouldn't.

## Merging with #24225

Tried in a copy, with `f65c07955a2`. Four files conflict: `types.ts`, the form (three places), its test and `navigation.yml`. With the steps below, all Vitest tests of the form and its card passed.

| Place | What to do |
| --- | --- |
| `types.ts` | Keep `ownLabel` and `label` from here, and add `referenced_by_report` in both places |
| Comment of `selectedInputSteps` | Keep the one from #24225 |
| When the form opens | Keep this branch's code, with `props.fromPageId`. Drop `uniqueInputLabel` and its loop |
| `exposeOutput` | Keep this branch's. The code from #24225 that stars an output again when its step is checked then numbers it too |
| `navigation.yml` | Keep the lines of both |
| The two notebook tests from here | Call `mountForm("history-1", "page-1")` |

**The last row is easy to miss.** #24225 passes the page as a prop, so `mountForm()` no longer opens from a notebook. "numbers the labels of outputs …" then fails, but "gives the name of an input the notebook doesn't use …" merges without a conflict and still passes, without testing anything.

#24225 also makes the server accept double quotes in labels, and removes them from suggested labels. Nothing in this form depends on that.

## Checked and fine

- **Order of actions.** A random test (60 forms, 30 actions each, names such as `T`, `T (2)` and `T  (2)`) starred, unstarred, checked, unchecked and renamed, without typing a taken output label. It was never blocked for equal names. The form before the expansion was blocked after 171 of the 1800 actions.
- **Labels a user might not expect.** An output keeps its number after the other star is removed, as inputs do. A typed label that is refused gets a number if its star is removed and set again. Both are reasonable.
- **A step label equal to a number the form chose.** Label a step `T (2)`, uncheck it, let an input become `T (2)`, and check the step again: the form blocks and says why. The user typed that label, so this fits the rule.
- **Mapped runs.** Two cards can share one implicit collection job if its collections have different first jobs. Their outputs then have different names, so each needs its own label, and the numbering compares across cards. Copies of a collection are finding 1.
- **Comparing labels.** Inputs and step labels are compared as they are, output labels after trimming and collapsing spaces, as on the server.
- **Double quotes.** The server still refuses a label with one, as before. This branch changes nothing there.
- **Line breaks.** A line break in a suggested output label becomes a space when it is starred, so the server now accepts it. That is better than before.
- **Report.** A numbered label becomes `output="shared (2)"`. Galaxy's validator accepts it in a block and inside text. Labels that the server adds itself look different (`shared_2`), but that isn't from this branch.
- **Tests.** Each new one covers a rule of its own: the number when the form opens, room for the number, a step label that took a name, and the message. The changed test still checks that a typed label is refused. The browser test is the only one that shows that two real runs get the same suggested label, and that the server accepts the result. I read it and didn't run it.

## How it was checked

The branch's Vitest file passes. Extra tests ran in copies of `client/` under `/var/tmp/N/review2`, now removed. The worktree is unchanged.
