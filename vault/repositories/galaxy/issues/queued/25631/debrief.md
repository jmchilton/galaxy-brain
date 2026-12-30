# Debrief

Prepared 2026-12-30 against dev `e5a2d71a4f2`. One subagent review round.

## Recommendation

Post it as one issue. It is a real gap with a small number of causes, and no duplicate was found. The cards can be the first pull request.

## Changed in review

- The draft said a keyboard user can't import a workbook as a collection. The upload arrow beside the title now works (#24113, #25552) and takes a filled-in workbook, so the claim is narrower.
- Connect output: `keydown` alone isn't enough, because holding Enter repeats. The entries should also accept Space.
- Ace's keyboard option adds a Tab stop, and Enter is then needed to type.

## Compared with field_guides-6

Its own list has the same blockers, so the proposal didn't change. It showed that three more guides (airway, fly, yeast) need An Existing Collection, which has no keyboard route. It says #24113 isn't in release_26.2; #25552 has since fixed the arrow there.

## Not verified

- The notebook and workflow editor rows weren't repeated on dev. Their files are unchanged since the build they were seen on.
- The upload arrow with a keyboard, and the export wizards' cards: from reading the code.
- On an unconnected output, Enter on Connect output probably adds a connection unasked. Not tried, and not in the proposal.

## Elsewhere

- #25498 (open) rewrites `ConnectionMenu.vue` and keeps `keyup.enter`. The Connect output fix will conflict.
- #16973 is a similar gap in the workflow run form. Different control, not linked in the proposal.
- galaxy-field-guides PR #11 says four Evo2 controls need a mouse. Three of them worked by keyboard in other guides' runs, and nobody has properly tried Workflow Run Settings; see section D of [raw](raw.md).
