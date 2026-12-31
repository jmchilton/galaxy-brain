# Scope evaluation

Run via Opus 5.6 at high effort.

**Recommendation: keep the scope as implemented.** It covers this branch's rows of the issue, and every table with `clickable-rows` can now be used by keyboard.

One small thing for John to decide: whether to add a one-line fix for a link in `JobStepJobs` that also opens a dialog (below). It's an older bug and no reason to hold the branch.

## Possible Decompositions

The branch adds about 270 and removes about 205 lines of client code, plus about 340 lines of tests and test helpers. It could split into:

1. **Test groundwork:** the baseline tests and the `tab_to` move (commits 1 and 2).
2. **Cards:** `SelectableCard`, its keyboard fix and the history export browser test (commits 3 and 5).
3. **Tables:** the table refactoring, `GTable`'s row button, the dialogs, the other tables, and the data library and remote files browser tests (commits 4, 6, 7 and 8).

Pieces 2 and 3 can land in either order after 1. The sample sheet browser test uses both a card and the dialog, so it goes with whichever lands last.

## Scope: as implemented (recommended)

The wizard and export cards, the selection dialogs, and a row button in `GTable` that the seven other tables without a keyboard control use.

| Pros | Cons |
|---|---|
| <ul><li>Fixes each cause once, in the shared component, as the issue proposes</li><li>Covers the tables the issue says "need a look"</li><li>A new table gets the button by naming a column</li></ul> | <ul><li>Two causes in one pull request</li><li>A new clickable table can still forget to name a column</li></ul> |

## Scope: also stop the job link from opening the dialog

In a workflow step's job table, "View Job in New Tab" opens the tab and also the job's dialog behind it. A quick component test confirmed it. `dev` has the same bug.

| Pros | Cons |
|---|---|
| <ul><li>One line, `@click.stop`, on a link this branch already moves</li><li>`SelectableCard` already treats links this way</li></ul> | <ul><li>Not about keyboard access: the mouse does the same</li><li>Changes behavior nobody has reported</li></ul> |

<details>
<summary>A more general version</summary>

`GTable` could ignore row clicks that come from a link or control in the row, as `SelectableCard` does. Several tables now stop those clicks by hand. It would have to let the row button's own click through, and all tables with clickable or selectable rows would need a check. That is a separate change.

</details>

## Scope: use the row button in the remote file browser too

`RemoteFileBrowserContent` has its own button on each folder icon. It works by keyboard, but every one is named "Open directory", so a screen reader user can't tell them apart.

| Pros | Cons |
|---|---|
| <ul><li>Clearer names</li><li>The two remote file tables would work alike when picking files</li></ul> | <ul><li>When folders can be picked, a row click selects the folder, so the icon button must stay there</li><li>Already works by keyboard, so it isn't this issue's bug</li></ul> |

Better as a follow-up.

## Scope: also fix the registration form's panels

`RegisterForm.vue` has two headers with `role="button"` that can't take focus.

| Pros | Cons |
|---|---|
| <ul><li>Same kind of bug, on a page new users see</li></ul> | <ul><li>Neither a card nor a table row, so it shares no code with this branch</li><li>An unrelated page for the reviewer</li></ul> |

Better as its own issue, as the first round said.

## Scope: contract to the original

Drop the table work and go back to the [original scope](alts/original_scope.md).

| Pros | Cons |
|---|---|
| <ul><li>Smaller diff, and no change to `GTable`</li></ul> | <ul><li>Data libraries, remote files and workflow search would need a mouse again</li><li>`SelectionList` would need a button of its own again</li></ul> |

## Raised by the reviews, no scope change needed

- **Focus is lost when a library or folder opens:** Tab still reaches the new rows. Moving the focus to the new list would be nicer, but is a separate improvement.
- **"Learn more" no longer picks its card:** intended, and easy to restore.
