**Title:** Extracting a workflow names an input "Table (2)" because of a deleted dataset

When a workflow is extracted from a history, an input gets a number after its name if an input above it in the list has the same name, even if that one isn't ticked.

For example, upload a file as `Table`, delete it, and upload the right file as `Table`:

| Extraction form | Workflow input today | Expected |
| --- | --- | --- |
| ☐ Table (deleted)<br>☑ Table **(2)** | `Table (2)` | `Table` |

The history shows one dataset called Table, and the workflow has one input, so the number has no visible reason. **Renaming the input to `Table` doesn't help:** Galaxy says "Input renamed", and the name is still `Table (2)`.

It needs no deleted dataset:

- **Extracting from a notebook:** an input that the notebook doesn't use isn't ticked. If it is higher in the list, it has the same effect.
- **Unticking one of two inputs:** the other one can't be renamed to the name of the unticked one.

26.1 doesn't do this. It is new in 26.2, which isn't released yet.

<details><summary>To reproduce</summary>

1. In a new history, paste some text as a dataset called `Table`. Wait until it is green, then delete it.
2. Paste other text as a second dataset, also called `Table`.
3. Run a tool on the second one.
4. Choose **Extract Workflow** in the history menu. The ticked input is called `Table (2)`.
5. Rename it to `Table` with the pencil. It is still called `Table (2)`.

To get the name in the form, tick the deleted input, give it another name, and untick it. Then rename the good one.

</details>

<details><summary>Cause</summary>

`uniqueInputLabel` in `WorkflowExtractionForm.vue` adds the number, because the server refuses two inputs with one name. It looks at all inputs in the list, both when the form opens and when an input is renamed. Only ticked inputs are sent to the server, and the form's own check for equal names (`hasDuplicateStepLabels`) looks only at those.

</details>

## Context

Related to 🔀 #22853, which added the numbers.

## Proposed Approach

Compare an input's name only with the other ticked inputs. When an input is ticked, check its name again, and add a number if it is taken.

<details><summary>Details</summary>

- Only `WorkflowExtractionForm.vue` changes, in three places: when the form opens, when an input is ticked, and when one is renamed.
- For a notebook, the form sets the ticks after it has made the names. That order has to be turned around.
- Ticking the deleted input in the example calls it `Table (2)`. The good one stays `Table`.
- Unticking an input changes no other name. If the other one is `Table (2)`, it keeps the number until the user renames it.
- Two ticked inputs never have the same name, because a name is checked each time an input is ticked or renamed.

</details>

## Alternative Approaches

Naming the ticked inputs first is a smaller change, but solves only part of it.

<details><summary>Alternatives In Detail</summary>

### Alternative: Name the ticked inputs first

<details><summary>Description</summary>

#### Details

Keep all names in the list different, but give the plain name to a ticked input.

#### Why the proposed approach is preferred

The list would open with the right names. But after unticking an input, its name would still be taken, and renaming another one to it would still add a number.

</details>

</details>
