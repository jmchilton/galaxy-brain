Follow-up to 🔀 #25547 - fix accessibility failures and console warnings found by rendering Galaxy's client components on their own.

In Galaxy today, a history item is a button that contains other buttons: display, edit, delete, a select box and tags. So are the cards in **My Histories** and **My Workflows**, and the section titles in tool search. Web standards don't allow controls inside a button: assistive technology may treat everything in it as plain text, so a screen reader can miss them. Other controls have no name at all: the select box on a history item is announced only as "button".

Galaxy's E2E tests already run axe on the history panel, but only while it is empty. With items in it, the same check fails before this change:

| axe check in E2E tests, "moderate" and up | Before | After |
| --- | --- | --- |
| History panel with three datasets, while selecting | ❌ `button-name` (critical), `nested-interactive` (serious) | ✅ |
| Cards in **My Histories** | ❌ `nested-interactive` (serious), `duplicate-id-active` (serious) | ⚠️ `duplicate-id-active` |

❌ fails, ✅ passes, ⚠️ one known failure left. The history panel's closed "switch to history" dialog repeats the cards' ids. This PR doesn't change that dialog, so the new test excludes the rule by name.

The component stories on 🌿[vitest_story_play](https://github.com/jmchilton/galaxy/tree/vitest_story_play) go further. They render components on their own in Chromium, add axe's check for WCAG 2.2 target sizes, and fail on console warnings. Run with and without this change:

| 592 stories | Without | With |
| --- | --- | --- |
| Stories that fail axe | 109 | 0 |
| Stories with console warnings | 7 | 0 |

The most common failures were small targets, nested controls, missing labels and low contrast. Small targets, low contrast and links marked only by colour affect sighted people too.

***The new E2E checks cover history items and history cards only.*** The 24px sizes have no automated check until the component stories land.

***Mouse, keyboard and drag-and-drop work as before, apart from the bugs fixed below and a few tab stops that did nothing.*** New E2E tests cover keyboard use, shift-click ranges, deleting collections and the tool panel's section buttons. Their behaviour checks are in the first commit and pass there too, before any of the fixes.

## What changed

| Area | Fix |
| --- | --- |
| Cards, history items, activity settings, tool sections | Controls no longer sit inside a button |
| Forms, tables, charts, progress bars, drilldowns | Missing names and labels; no empty headings |
| Activity bar, job details, multiselect | Valid list markup |
| Filled red buttons, page diffs, tool source, code rows | Text contrast of at least 4.5:1 |
| Small icon-only buttons and links | At least 24 by 24px, or that much spacing |
| `FormSelect`, the paired list builder, data dialog search | Console warnings gone |

There is one commit per area, after a commit of baseline tests and three of refactoring, so it can be read commit by commit. About a third of the files are tests. History items and cards need the closest look.

***This doesn't make Galaxy fully accessible.*** It fixes what the component stories found. Known gaps left for later: green, yellow and orange buttons are still below 4.5:1, transparent red ones are just below it on grey (4.49:1), bar chart legends can't be reached with the keyboard, and the drag handle beside panels is 6px wide.

## What people will notice

***Nothing is redesigned.*** Links in rendered text are underlined and some icons moved. The rest is a few pixels of spacing and slightly darker text.

![History panel while selecting, before and after: the icons sit slightly further apart and the rows are a few pixels taller](screenshots/history_items_before_after.png)

- **Links in rendered text are underlined**: pages, reports, tool help, notifications, library descriptions. In most places only their colour set them apart until now.

  ![Library description before and after: the link is underlined](screenshots/library_description_before_after.png)
- **"Show full section" in tool search moved** to the right edge of the row, and so did a section's own links.

  ![Tool search before and after: the filter icon moved from beside the section name to the right edge](screenshots/tool_section_actions_before_after.png)
- **Cards are named by their title** for screen readers, and history items by number and name, with whether they are expanded or selected.

<details><summary>Smaller visible changes</summary>

- History items are a few pixels taller while selecting, and their icons sit slightly further apart.
- Deleting a collection is one menu button, not a button inside a button. The two choices are the same.
- Drilldown options sit 6 to 8px further right, and workflow output labels about 8px.
- A focused card has a blue border instead of a grey one.
- Added and unchanged lines in diffs are darker.
- Small icon-only buttons are at least 24px across the client.
- There is a small gap beside the toolbox in the Markdown editor and beside the panel in the custom tool editor.
- Upload rows without parts no longer look clickable.
- "(more)" in library folders is darker, and the "view" link in dataset details is underlined.

</details>

<details><summary>Bugs fixed on the way</summary>

- Clicking a file name or "Copy link" in an expanded upload batch collapsed the batch.
- "(more)" on a long library description also selected the row.
- Converted datasets under a history item couldn't be opened with the keyboard.
- Two of the three page diff views left out the last line of a page that doesn't end in a newline.
- The "move up" button of a record field had a "move down" tooltip.

</details>

<details><summary>Why are history items and cards built differently?</summary>

A card gets a real button beside its content that stands for the card and takes the focus. A history item stays the focus target itself, as a named group, because arrow keys, selection and dragging all depend on that. Its action is also offered to screen readers as a separate button. Using one pattern for both is a design question for later.

</details>

## Risks

Risks are minimal - this change doesn't lock Galaxy into particular difficult to change choices (a two-way door).

<details><summary>Risk Review Advice</summary>

The markup of history items and cards changed the most, and they carry the most behaviour: focus, arrow keys, range selection and dragging. Existing E2E tests cover dragging history items into a page and into another history.

Three changes reach the whole client: the 24px minimum in `GButton`, which is in the shared UI package; the underline for links in rendered HTML; and the edited `vue-multiselect` patch, which moves the listbox role and id to the element that scrolls.

External CSS or scripts that rely on `role="button"` or on the old nesting in history items, cards, the activity bar or tool sections may need to change.

</details>

## Context

Builds on 🔀 #25547, whose commit is included here until it merges. Needed by 🌿[vitest_story_play](https://github.com/jmchilton/galaxy/tree/vitest_story_play) (🔀 #24300), whose component stories found these problems and fail without the fixes. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All nine items pass.</summary>

- [x] What does the user see when it fails? Nothing new: the branch adds no requests or error messages, and existing ones are unchanged.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They look for roles, names and labels, and run the real chart library and form fields.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, in the first commit, `1dd798e1bd7`.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Only labels, button tooltips, spacing and card focus change in the editor and the workflow list.
- [x] Who hits this in practice and what is the evidence? Keyboard and screen reader users: without this change, 109 of 592 component stories (in a later branch) fail axe and 7 raise console warnings.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: keeping cards and history items as buttons is simpler, but a button can't contain their other controls.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fix_client_a11y_warnings/pr_checklist/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Scope Evaluation](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_SCOPE_EVALUATION.md)

<details><summary>Keep everything, with a few related fixes added. John chose one PR over splitting it.</summary>

Added after the evaluation: the remaining form labels, a wrong tooltip and an empty table header, the upload batch that collapsed when a file in it was clicked, and axe checks on a filled history panel and on history cards. Left out: the activity bar no longer adds a shortcut for a dataset dropped on it, which is an older bug and not about accessibility. Button colours, a shared 24px size and one pattern for cards and history items need design decisions.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fix_client_a11y_warnings/scope_evaluation/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [Cursor's Thermo Nuclear Review](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/prompts/thermo-nuclear-code-quality-review.md)

<details><summary>Six findings fixed, eight left alone.</summary>

Fixed, among others: three copies of the page diff markup, library column labels that could never be translated, and a card name that went stale. Left, mostly because it is older or a design question: the size of <code>GCard.vue</code>, a shared 24px token, and list selection knowing about the card's button.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fix_client_a11y_warnings/thermo_nuclear_review/). Run via Claude Opus 5.6 at high effort.

</details>

### ✅ [John's Galaxy Test Challenges](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_CHALLENGE_TESTS.md)

<details><summary>Unit tests that faked browser focus were replaced by E2E tests.</summary>

Seven E2E tests were added for keyboard use, range selection, deleting collections and the tool panel. Unit tests that repeated a constant or passed without the change were dropped or rewritten. Not covered here: contrast and 24px targets, which the component stories check, and starting a range from a card whose checkbox was used before.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fix_client_a11y_warnings/test_challenges_debrief/). Run via Claude Opus 5.6 at medium effort.

</details>

### ✅ Second Frontier Model Review

<details><summary>Five findings, four fixed.</summary>

Fixed: "(more)" in a library folder also selected the row, converted history items couldn't be opened from the keyboard, hidden table labels showed in stacked tables, and two components kept the same column list. Not fixed here: the older activity bar bug. It reviewed an earlier version of this branch, before the hardening changes.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fix_client_a11y_warnings/codex_review/). Run via gpt-6.3-astra.

</details>

### ✅ [Refactoring of base branch](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/GX_PROCESS_REFACTOR_BASELINE.md)

<details><summary>One commit of baseline tests and three of refactoring come first.</summary>

The refactoring shares the remote file browser's columns, the visually hidden style and the page diff markup. The last one also makes two diff views show a last line they used to leave out.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/fix_client_a11y_warnings/baseline_refactor/). Run via Claude Opus 5.6 at medium effort.

</details>

## How to test the changes?
- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).
- [x] Instructions for manual testing are as follows:
  1. In a history with a few datasets, press Tab until an item has focus. Enter opens it, the arrow keys move between items, and Shift with an arrow key selects.
  2. Run the axe browser extension on the history panel while selecting items. It no longer reports buttons without names or nested controls.
  3. With a screen reader, move through the history: each item is announced by number and name, with whether it is expanded.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
