# Implementation debrief

## The bug

`cat1` over a linked list a1-a3 and an unlinked list x1, x2 gives a `list:list`, but only 2 of the 6 outputs were under the right identifiers. Nothing reported it. Only API requests with `"linked": false` are affected. (Corrected while polishing: this said the tool form offers "Unlinked". Only the workflow run form does, and that uses other code.) Two unlinked collections had the same problem when their input names aren't in alphabetical order.

`MatchingCollections.structure` nests unlinked collections, sorted by input name, around the linked ones. `build_combos` made the jobs with the linked inputs outermost and the unlinked ones in tool order. The nth job fills the nth output element.

In the nested request formats (`21.01` and `request`) linked plus unlinked collections failed instead, with a `DetachedInstanceError`: combinations were made by deep-copying ones that already had model objects in them.

## The fix

- `order_multi_input_loops` in `tools/parameters/meta.py` puts the loops in the order of the output structure. Batches of individual datasets have no level in it and go outside. Runs without collections keep their job order.
- `build_combos` takes that list of loops and copies only the request, never the model objects.

A first version sorted all unlinked inputs outermost. A probe showed that it mislabelled an unlinked list with linked individual datasets, which is right on `release_26.2`; a unit test covers the order now.

## Checks

- `test_map_over_linked_and_unlinked_collections` fails on `release_26.2` in all three request formats, and passes here.
- `test_tools.py` map-over, multirun, linked and batch tests: 29 passed.
- `test_tool_execute.py` unlinked, multirun and map-over tests: 43 passed. The rest of the file: 106 passed.
- Unit, tools and dataset collections: 1286 passed, 1 skipped, 2 xpassed.
- mypy on the changed modules: no errors in them; ruff, black and isort clean.
- Run with a virtualenv borrowed from another worktree, slightly older than this base's pins.

## For the merge forward

`mapping_axes_model` keeps the same nesting (unlinked by name, linked innermost), so the job order here fits it.

No independent review yet.
