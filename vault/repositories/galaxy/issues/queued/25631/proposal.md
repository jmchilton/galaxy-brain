# Some import, sample sheet, notebook and workflow editor controls need a mouse

Some steps in importing data, building sample sheets, writing notebooks and editing workflows can't be done with a keyboard.

| Where | Control | With a keyboard |
|---|---|---|
| Rule Based Data Import | **Datasets** / **Collections** cards | ❌ Tab skips them |
| Rule Based Data Import | Source cards, such as **External Workbook** | ❌ Tab skips them |
| Sample sheet builder | Source cards, such as **Pasted Table** and **An Existing Collection** | ❌ Tab skips them |
| Sample sheet builder | **Select collection** card, and the collections in the dialog it opens | ❌ Tab skips them |
| Notebook editor | Text and code cells | ❌ Tab, Shift+Tab and Escape don't leave the cell |
| Workflow editor | A step's box, which opens its settings | ❌ Tab skips the box |
| Workflow editor | **Connect output** on a connected step | ⚠️ Enter opens the menu and removes the connection |

❌ the control can't be reached, or can't be left. ⚠️ works, but changes the workflow unasked.

In the import wizard, **Datasets** and **Remote Files** are preselected, and a keyboard user can't change either. So they can't paste a table of links or download the blank workbook. The one way round is the upload arrow beside the title, which only helps with a workbook that is already filled in. In the sample sheet builder they can't describe an existing collection at all.

Some of the other rows have workarounds, but they are hard to find. WCAG 2.1 covers the ❌ rows at its lowest level, in [2.1.1 Keyboard](https://www.w3.org/WAI/WCAG21/Understanding/keyboard.html) and [2.1.2 No Keyboard Trap](https://www.w3.org/WAI/WCAG21/Understanding/no-keyboard-trap.html).

<details><summary>Steps to reproduce</summary>

- **Import cards:** open **Rule Based Data Import** and press Tab until the focus leaves the page. It stops at the upload arrow, the step numbers and **Next**, never at a card.
- **Sample sheet cards:** in the run form of a workflow with a sample sheet input, choose **Create** and press Tab.
- **Collection dialog:** in the same builder, click **An Existing Collection** and **Next**, then press Tab. It reaches the search, the table's header and **Cancel**, but no collection. After Escape, it doesn't reach the **Select collection** card either.
- **Notebook cell:** in a notebook's **Editor**, add a **Heading 1** cell and Tab into its text. Tab now types spaces.
- **Step's box:** in the workflow editor, press Tab. It reaches the buttons inside a step, never the step itself.
- **Connect output:** in a workflow with two connected steps, Tab to **Connect output** on the first and press Enter once. The connection is gone, and Escape doesn't bring it back.

</details>

<details><summary>What was checked, and on which version</summary>

- All rows were seen in a browser on `release_26.2` (`fe84c387a65`).
- The cards and the collection dialog's rows were checked again on `dev` (`e5a2d71a4f2`) in component tests. They have nothing to focus and no key handlers.
- The notebook and workflow editor rows weren't repeated on `dev`. `CellCode.vue`, `Node.vue` and `ConnectionMenu.vue` haven't changed since that build.
- The upload arrow did nothing in that build. It has since been fixed on both branches (#24113, #25552). That it now works with a keyboard comes from reading the code.
- The fixes proposed below for the notebook cell and **Connect output** were tried in Chromium on small test pages, not in Galaxy.

</details>

## Context

Found while writing step-by-step guides for Galaxy 26.2, which have to tell readers where they need a mouse. A follow-up to 🔀 #24055, which made the collection type cards in the import and list wizards work with a keyboard on `dev`. Related to 🎯 #23732, which covers hover popovers, and 🎯 #24335, which covers focus after the notebook's cell menus close.

## Proposed Approach

Fix each cause once, in the shared component where there is one: a selectable wizard card, table rows, the notebook's code cell, and the workflow step. Each can be its own pull request, starting with the cards, which cover the most rows.

<details><summary>Changes by cause</summary>

- [ ] **Wizard cards.** Move the `role`, `tabindex` and key handling that #24055 added in `CollectionTypeCards.vue` and `WhichBuilder.vue` into one selectable card component that also tells screen readers which card is selected. Use it in `CreatingWhat.vue`, the six `SourceFrom*.vue` files, `SelectCollection.vue` and `SelectDataset.vue`.
- [ ] **The same card pattern elsewhere.** `HistoryExportWizard.vue`, `InvocationExportWizard.vue` and `ExportFormatSelector.vue` also use a `BCard` with only a click handler. This comes from reading the code. Some of these cards contain links, so Enter on a link must not choose the card.
- [ ] **Collection dialog.** In `SelectionList.vue`, folders are buttons but the items to choose are plain text. Make them buttons too. They need no click handler of their own, because the row already handles the click. Other tables with `clickable-rows` in `GTable` need a look.
- [ ] **Notebook cells.** Turn on Ace's `enableKeyboardAccessibility` in `CellCode.vue`. Tab then stops at the line numbers and at the cell, Enter starts editing, and Escape followed by Tab leaves. Ace tells screen readers about these keys. Show them near the cell for everyone else.
- [ ] **Workflow step.** `Node.vue` already handles Enter on its header and body, but neither can take the focus. Give the step one focusable control that opens its settings.
- [ ] **Connect output.** `ConnectionMenu.vue` acts on `keyup.enter`, so releasing the Enter that opened the menu triggers its first entry. Act on `keydown` instead, and ignore repeats (`event.repeat`), or holding Enter would still trigger it. Opening the menu with Space is already safe, but its entries ignore Space. They should accept it, because the button's label says to press it. #25498 also changes this file, so coordinate with it.
- [ ] **Tests.** For each fix, a test that uses only keys and fails before the change. Component tests are enough for the cards and the dialog. The notebook cell and **Connect output** need a real browser, because jsdom doesn't move the focus on Tab or turn Enter into a click.

</details>

## Alternative Approaches

We could add `tabindex` and key handlers to each card, or switch the wizards to a clickable `GCard`. The first is quicker, but every new card can miss them again. The second may be how the shared card gets built, once `GCard` can say which card is selected.

<details><summary>Alternatives In Detail</summary>

### Alternative: patch each card

<details><summary>Description</summary>

#### Details

Copy the `role`, `tabindex` and key handlers from `CollectionTypeCards.vue` to each `BCard`. This is small enough to backport to `release_26.2`, where the collection type cards need it too.

#### Why the proposed approach is preferred

Every new card would have to remember the same attributes. It is still a reasonable choice for a backport.

</details>

### Alternative: use a clickable `GCard`

<details><summary>Description</summary>

#### Details

When it is `clickable`, `GCard` on `dev` has a real button beside its content. It works with a keyboard, and keys pressed on links inside the card don't choose it.

#### Why the proposed approach is preferred

It isn't ruled out as the base of the shared card. `GCard` would need to tell screen readers which card is selected, and its header and layout differ from the wizard's cards.

</details>

</details>
