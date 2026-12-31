Run via gpt-6.2-sol (Codex CLI 0.180.0; it reported no effort).

# Codex review

Codex reviewed the branch's own commits read-only and reported three defects, all in the new refit logic of `useAgGrid`. I confirmed each against the code and AG Grid 31.3.4, and fixed all three.

The strict quality review that followed replaced that logic with AG Grid's column `flex` ([thermo_nuclear_review.md](thermo_nuclear_review.md)), so none of the three can occur on the working branch. The fixes below remain on alt `issue_25633_paired_names_narrow_26_2_alt_refit_on_resize`. Codex has not reviewed the flex design.

Not acted on: nothing.

Codex's local sandbox failed to start, so it read the pushed comparison at `fb7142f5668` instead of the worktree. That head predates the test challenge and E2E polish commits, which touch tests and selectors only; the refit logic it reviewed was unchanged apart from a simpler size guard.

## Details

### 1. P2: clicking a resize handle disabled refitting without changing a width

`client/src/composables/useAgGrid.ts`. The handler treated every `uiColumnResized` event as the user choosing a width. AG Grid sends a finished event when a resize handle is released even if nothing moved (`resizeColumnSets` dispatches when `atLeastOneColChanged || finished`), so a click on a handle stopped the columns from fitting when the panel closed.

**Confirmed and fixed.** Only an unfinished `uiColumnResized` event, which the grid sends for each change in width during a drag, or a double-click autosize counts as the user sizing a column. `test_build_paired_list_columns_fit_grid_width` now clicks the Dataset(s) handle before closing the panel. I did not run that test against the old handler.

### 2. P2: a replacement grid inherited the previous grid's lock

The flag lived for the life of the composable. In modal mode the builder unmounts its grid for the auto-pairing step and mounts a new one, which would never refit if the user had dragged a column in the old one.

**Confirmed and fixed.** `onGridReady` clears the flag.

### 3. P2: the workflow run form's redraw bypassed the protection

The builder exposed the raw `resize` as `redraw`, which `FormDataWorkflowRunTabs.vue` calls when the Create tab is shown again. That reset a dragged width. The behavior predates this branch, but it contradicted the rule the branch adds.

**Confirmed and fixed.** The composable returns `refit`, which fits unless the user sized a column, and the builder exposes that as `redraw`.
