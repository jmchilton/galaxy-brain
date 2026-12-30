# Review debrief

Run via Opus 5.6 at high effort.

Acted on every finding but one nit.

Fixed:
- Put `@retry_assertion_during_transitions` back on `assert_workflow_has_changes_and_save`; moving `tab_to` had taken it. All three branches had the slip.
- Job and invocation IDs in the selection dialog keep the text color; they had turned magenta.
- Reverted the unrelated event name changes in `InvocationExportWizard.vue`.

Not acted on:
- `SelectableCard` repeats the overlay button of `GCard`: kept separate, since `GCard` has no selected state and a different header and layout.

<details>
<summary>Full review</summary>

**Verdict:** the client change is sound and I found no functional bugs in it. Fix one real test-infrastructure bug before handoff. The same slip is on both sibling branches.

## Real bug

**1. `lib/galaxy_test/selenium/framework.py:687` - moving `tab_to` took another method's retry decorator**
- `tab_to` was inserted between `@retry_assertion_during_transitions` and `def assert_workflow_has_changes_and_save` (now line 699). On `origin/dev` the decorator belongs to the latter.
- **Lost retry:** `assert_workflow_has_changes_and_save` no longer retries. It asserts `not save_button.has_class("g-disabled")` straight after an edit, so a save button that enables a moment late now fails at once. `test_workflow_editor.py` calls it 45 times, so expect flaky failures there. This is in effect an accidental test weakening.
- **Unwanted retry:** `tab_to` now restarts its Tab loop from wherever the focus is after a stale-element error. The original had no decorator.
- **Fix:** put the decorator back.
```diff
-    @retry_assertion_during_transitions
     def tab_to(...):
         ...
+    @retry_assertion_during_transitions
     def assert_workflow_has_changes_and_save(self):
```
- `jmchilton/issue_25631_keyboard_notebook_cell_26_2` and `jmchilton/issue_25631_keyboard_workflow_editor_26_2` have the same misplacement (decorator at 691, undecorated method at 703). I checked the local remote-tracking refs without fetching.

## Unintended look change (small)

**2. `client/src/components/SelectionDialog/SelectionList.vue:179` - job and invocation IDs change colour**
- Encoded names went from `<pre><code>` to a bare `<code>`. These are the Job and Invocation pickers in `MarkdownDialog.vue`.
- Bootstrap's `pre code` inherits its colour, but bare `code` uses Galaxy's `$code-color` (`#c2266e`), so the IDs turn magenta. The `color: inherit` on the button doesn't reach the `code` element.
- Rows also lose the `<pre>`'s 1rem bottom margin, which is probably an improvement.
- **Fix:** add `.selection-dialog-name code { color: inherit; }`, or state that the change is intended.

I read this from the CSS and did not see it rendered.

## Cheap nits
- `InvocationExportWizard.vue:379-380`: `@onDismissSts` / `@onDismissRemote` became hyphenated. Both forms compile to the same handler, so it is harmless. It matches an existing eslint warning but is unrelated, and `@onRecordSelected` in the same file was left alone. Revert it to keep the diff focused.
- `SelectableCard.vue` repeats the overlay-button technique and CSS of `GCard`'s `.g-card-click-target`. A separate component is reasonable, since `GCard` has no `aria-pressed` and a different header and layout. Say so in the PR description, because a reviewer will ask.

## Checked, no problem found
- **Events:** one `select` per click on the button, title, body or text. Links, inputs and labels inside a card keep their own clicks. Not selecting a card when its link is followed is a deliberate change, described in the commit message.
- **Table rows:** the item button has no handler and its click bubbles to GTable's row once. Selectable rows keep plain text plus the checkbox, and folders still use `.stop`.
- **Selected state:** an unset `selected` stays `undefined`, so there is no `aria-pressed` and the border is primary, as before for `SelectCollection` and `SelectDataset`. Header variants and the h4 titles match the old markup. No call site had a disabled state.
- **Accessibility:** no nested controls, the name comes from the title, the description from the slot, and there is a `:focus-visible` outline. The buttons are `type="button"`, so they can't submit a form.
- **@vue/compat:** `aria-pressed="false"` is kept because it is passed as a string. `class` and `data-*` attributes reach the card root.
- **Selectors:** the card, export and selection-dialog entries in `navigation.yml`, and the matching ones in `upload_activity_helpers.py`, still match the new markup. `button.selection-dialog-folder` is still only on folders.
- **Other pickers:** I found no other clickable `BCard` pickers. `ExportOnCompleteWizard` and `FormCollectionType` get the fix through shared components. `RegisterForm.vue:117` and `:131` have `BCardHeader role="button"` with no `tabindex`, which is an older, separate gap outside this issue.
- **Tests:** the Enter/Space unit cases in `CollectionTypeCards.test.ts` became clicks on the card and its button. That is reasonable, since jsdom doesn't turn keys into clicks and the new E2E test presses real keys on the source cards, which share the component. The `WhichBuilder.test.ts` edits are needed and no looser. Item 1 is the only weakening.
- **Runs:** vitest on Collections, Common, SelectionDialog, both export wizards, DataDialog and FilesDialog gave 80 files and 582 tests passed. eslint gave 0 errors on the main touched files (existing warnings only). prettier is clean on `SelectableCard.vue` and `SelectionList.vue`, and ruff on the three Python files.

## Not checked
- No browser or E2E run, so the focus ring, hover borders and layout come from reading the CSS.
- I did not run `vue-tsc` or mypy.
- The debrief says the new E2E test was never run against the old client, so its red state is unproven.
- No security concerns came up.

</details>
