Run via Opus 5.6 at high effort.

# Test challenges debrief

Trimmed the unit tests to what the browser test can't cover (repeats of a held key, read-only graphs, Tab order, Duplicate), and made the browser test check that the right step opened.

## Changed

`Node.test.ts`
- Merged "has a button before its other controls that activates it" and "doesn't promise to open the step in a read-only graph" into one parameterized test, "is activated by its first button". It now also checks that the button works in read-only graphs, not only its label.
- "isn't activated by Enter on the controls inside it" is now "isn't activated by Enter on Duplicate". The Connect output half was dropped: the browser test presses Enter there and checks that no inspector opened.

`NodeOutput.test.ts`
- Merged "connects once while held on an entry" and "ignores the end of the key press that opened it" into "ignores the repeats of a held key", run for Enter and Space. The keyup checks were dropped: every real key press in the browser test includes the release.
- "isn't offered in a read-only graph" stays, with a shared mount helper. No need to attach to the document.

`test_open_step_and_connection_menu_with_enter`
- Ends by checking that the inspector's label field says `first_cat`, instead of only that an inspector is visible.

## Kept

- The editor row of "is activated by its first button" overlaps the browser test on the label and activation. Kept because only it checks that the button comes before the step's other controls.
- "keeps Enter on the tool recommendations button from activating the node" (on the base before this branch): the branch dropped its second half, Enter on the header. Its replacement, activating the step through the new button, is covered by the unit test above and by the browser test.
- No API or integration test applies.

## Checks

- With the base's `Node.vue`, `NodeOutput.vue` and `ConnectionMenu.vue`, all 6 new unit cases fail. Five fail at an assertion; the read-only button case fails because there is no button to find.
- With the repeat check removed from `ConnectionMenu.vue`, both "held key" cases fail.
- `Workflow/Editor` vitest: 409 pass. The two edited files also pass at each commit.
- The browser test should still fail on the base at the focused menu entry's text (from reading; not run).
