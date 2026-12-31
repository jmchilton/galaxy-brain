# Re-scope debrief

Expanded, as the [scope evaluation](earlier_drafts/1/scope_evaluation.md) recommended (its scope 2). The original is kept as an [alt branch](alts/original_scope.md).

- **Opening and closing a step:** the step's button moves the focus to the step's settings, and closing them returns it to the button. The button does this, not the settings panel, so it also works when that step is already open. A mouse click on a step doesn't move the focus, but closing the settings or disconnecting with the mouse does, without a visible ring. The step's button ignores the repeats of a held Enter, which would otherwise reopen the settings.
- **Disconnecting an input:** the button is now named, after the input's label on screen. It disappears when used, so the focus goes to the step's button.
- **Connection menu:** Escape closes it and returns to Connect output. Steps without a label are listed by name instead of "null", which #25498 also fixes on `dev`.
- **Tests:** three unit cases, and the existing browser test now covers Escape, opening, closing and disconnecting.

The expansion is one commit, on top of the original scope. It adds a small module, `modules/stepFocus.ts`, that holds the IDs both sides use.
