# Scope evaluation

Run via Opus 5.6 at high effort.

**Recommendation: expand modestly.** Let `GTable` give a clickable row a real button, and use it in `SelectionList` and the seven other components whose rows only work with a mouse.

The issue asks for this: its approach is to "fix each cause once, in the shared component", it names table rows as one of the causes, and says the other tables with `clickable-rows` "need a look".

## Possible Decompositions

The branch has about 210 added and 175 removed lines of client code, plus tests. It could split into:

1. **Test groundwork:** baseline tests and the `tab_to` move.
2. **Cards:** extract `SelectableCard`, then the keyboard fix and its two browser tests. The sample sheet browser test also picks from the dialog, so its last part would move to piece 3.
3. **Dialog and tables:** the `SelectionList` fix, and the `GTable` work if the scope grows. It doesn't depend on the cards.

Pieces 2 and 3 can land in either order after 1.

## Which tables need a mouse

Read from the code on this branch, not tried in a browser.

| Table | What a row click does | With a keyboard |
|---|---|---|
| `DataLibraryUpload`, libraries | Opens the library | ❌ No control in the row, so no library can be opened |
| `DataLibraryUpload`, contents | Opens a folder or toggles a file | ❌ Folders can't be opened. Files have a checkbox |
| `RemoteFilesUpload` | Opens a source or folder, or toggles a file | ❌ Sources and folders can't be opened, so their files can't be reached. Files have a checkbox |
| `TrsSearch` | Shows the versions to import | ❌ A search result can't be imported |
| `ContainerIndex`, `ResolutionIndex` | Shows details | ❌ Details can't be opened. Selecting rows works |
| `JobsTable` (admin) | Shows job details | ❌ Details can't be opened. The links in the row only filter |
| `JobStepJobs` | Opens the job in a dialog | ⚠️ The dialog can't be opened, but a link opens the job in a new tab |
| `RemoteFileBrowserContent` | Opens or selects | ✅ Folders have a button, selectable rows a checkbox |
| `LibraryFolder` | Selects | ✅ Checkbox and links |
| `SelectionList` | Picks the item | ✅ Fixed on this branch |

So the debrief's list is right, with one softer case, `JobStepJobs`. The first four rows matter most, because they stop a user from importing data or a workflow.

## Scope: as implemented

The wizard and export cards, and the items in the selection dialogs.

| Pros | Cons |
|---|---|
| <ul><li>Covers this branch's rows of the issue</li><li>Ready for browser tests</li></ul> | <ul><li>Leaves the same bug in seven components</li><li>`SelectionList` gets its own fix for a problem of the shared table</li></ul> |

## Scope: a row button in `GTable`, used by every table that needs it (recommended)

A table names the column that holds its row's button. `GTable` then renders that cell's content in a native button, whose click reaches the row as it does now in `SelectionList`.

| Pros | Cons |
|---|---|
| <ul><li>Fixes the cause once, as the issue proposes</li><li>Small change per table</li><li>Replaces the hand-built button in `SelectionList`</li><li>New tables get it by naming a column</li></ul> | <ul><li>Touches a shared component with about 50 users</li><li>Needs a few more unit tests and at least one browser test</li><li>`GTable.vue` already has 1,317 lines</li></ul> |

<details>
<summary>Shape of the fix</summary>

- **Opt in, not on for every clickable row.** `RemoteFileBrowserContent`, `LibraryFolder` and selectable `SelectionList` tables already have a control in each row, and would get a second Tab stop.
- **Not `tabindex` and `role="button"` on the `<tr>`.** That takes away its meaning as a table row, and puts checkboxes and links inside a button.
- **Per row:** in the two upload tables, folders need the button but files already have a checkbox. The setting should accept a check for each row.
- **Rows that open details:** the four tables that do this also fill the `row-details` slot, so `GTable` can set `aria-expanded` on the button itself.
- **Column choice:** the content of the cell must not contain a link or button. `TrsSearch` should use the name, not the description, which can contain links. In `JobStepJobs` the ID cell holds a link, so either that link moves out of the button's cell or another column is used.
- **Focus:** opening a folder replaces the rows, and `DataLibraryUpload` rebuilds its whole table. Focus may be lost there, so this needs a browser test.
- **Tests:** `GTable.test.ts` for one `row-click` per button click, no button by default, and `aria-expanded`. All seven components already have unit test files; each needs a case that uses the button. A browser test should open a remote folder or a library with keys only.

</details>

## Scope: the same button added by hand in each table

Repeat what `SelectionList` does in the seven components, without touching `GTable`.

| Pros | Cons |
|---|---|
| <ul><li>No change to a shared component</li><li>Each table picks its own markup</li></ul> | <ul><li>Seven more copies of the button and its styles</li><li>The next clickable table has the same bug</li></ul> |

## Scope: `GTable`, but only the tables that block a task

As recommended, but only `SelectionList`, `DataLibraryUpload`, `RemoteFilesUpload` and `TrsSearch`. The admin tables and `JobStepJobs` follow later.

| Pros | Cons |
|---|---|
| <ul><li>Fixes the cases that stop an import</li><li>Smaller diff to review</li></ul> | <ul><li>Leaves four known cases for little saving once `GTable` can do it</li></ul> |

This is the fallback if the full version grows too large.

## Scope: also fix the registration form's panels

With external login preferred, `RegisterForm.vue` has two headers that open its panels. They have `role="button"` but can't take focus.

| Pros | Cons |
|---|---|
| <ul><li>Same kind of bug, on a page every new user may see</li><li>Small fix</li></ul> | <ul><li>Neither a wizard card nor a table row, so nothing is shared</li><li>Unrelated page for the reviewer</li></ul> |

Better as its own issue.

## Scope: tidy the card code further

Merge the six `SourceFrom*.vue` files and give `SelectableCard` the hover borders that four components define.

| Pros | Cons |
|---|---|
| <ul><li>Less repeated code</li></ul> | <ul><li>No gain for users</li><li>Changes how some cards look</li><li>Makes an accessibility fix harder to review</li></ul> |

## Scope: contract to the cards

Move the `SelectionList` fix to a branch of its own.

| Pros | Cons |
|---|---|
| <ul><li>One cause per pull request</li></ul> | <ul><li>The sample sheet builder would still need a mouse to pick a collection</li><li>Splits a browser test</li></ul> |

## Raised by the reviews, no scope change needed

- **"Learn more" no longer picks its card** (Codex): intended, and easy to restore.
- **No keyboard test for the invocation export wizard** (test challenge): it uses the same card in the same way as the tested history export wizard.
