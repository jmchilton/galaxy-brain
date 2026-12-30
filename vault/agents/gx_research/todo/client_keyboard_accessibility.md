# Component - Client Keyboard Accessibility

Document how the Galaxy client makes pointer controls work from a keyboard and tells screen readers about them, and how that is tested. Cover: clickable cards (`GCard`'s sibling overlay button and why it isn't nested, `role="button"` cards such as `CollectionTypeCards.vue` and `WhichBuilder.vue`, plain `BCard` click handlers), selected state (`aria-pressed` or none), clickable table rows (`GTable` `clickable-rows` and which consumers give each row a focusable control), Enter/Space on `keydown` versus `keyup` across focus moves and bubbling handlers, menus, Ace and Monaco editors' Tab handling, and the workflow editor's existing keyboard paths (`ConnectionMenu.vue`, `Node.vue`). Testing: what component tests can and can't show, Selenium/Playwright key helpers (`press`, `tab_to`, `active_element`), and the axe checks `@selenium_test` runs. Leave out tooltips and button rendering (see [[Component - Galaxy UI Buttons and Tooltips]]) and popover focus return (see the pending `popper_popovers_and_focus` and `gpopover_and_hover_popovers` requests).

## Why

Fixing galaxy#25631 needed the client's accepted pattern for each control, and it is spread over component code and branch debriefs. The buttons/tooltips note excludes cards, rows, menus and editors; the two popover requests cover only popovers.

## Requested by

- vault/repositories/galaxy/branches/active/issue_25631_keyboard_wizard_cards/index.md: card and table row patterns, selected state, links inside cards.
- vault/repositories/galaxy/branches/active/issue_25631_keyboard_notebook_cell_26_2/index.md: editor Tab trapping and how to hint the keys.
- vault/repositories/galaxy/branches/active/issue_25631_keyboard_workflow_editor_26_2/index.md: key event handling in the editor and keyboard E2E testing.
