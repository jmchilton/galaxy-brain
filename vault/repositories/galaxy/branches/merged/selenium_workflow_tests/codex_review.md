Run via gpt-6.2-sol at high effort.

# Codex review, third round

Codex made five findings on the branch at `727782ab34b`. I confirmed four against the code and fixed two; a third fix was tried and backed out because it broke an existing test; two are known limits left as they are. Codex's local command runner failed again, so it read the pushed branch on GitHub and ran nothing.

## Not acted on

- **A short title beyond the first page still times out.** A workflow named `QC` behind 24 newer ones cannot be opened by name: the server drops search words under four characters and the helper reads one page. This is true on `dev` as well. Codex points at a real improvement, searching with a quoted `name:` filter for an exact title, which would change how every open-by-name call searches. It is listed in the final debrief as a follow-up.
- **The Download test does not click Download.** A click handler that swallowed the click would go unnoticed. The framework has no download handling on either backend, so this stays a URL and response check.
- **A confirmed save is not waited for in `test_change_datatype`.** I added a separate save-finished wait and called it after the confirmation. The test then failed: once the saved workflow has reloaded, its next click on the output's configure toggle closes the section it means to open. The test passes on `dev` and on this branch only because that click lands before the reload. I backed the change out, since fixing that test's dependence on timing is outside this branch. It is listed in the final debrief.

## Acted on

- **The publishing test ignored the opt-out for new public objects.** It now carries `requires_new_published_objects`, as the API tests that publish do.
- **Report rows below the fold never load their item.** A report table row loads its dataset or collection only once the row has been in view. Both Report tab tests now scroll the row into view before waiting for its item, through one private helper and two row selectors.

<details>
<summary>Full review</summary>

1. **P1, correctness, `navigates_galaxy.py`.** The helper searches raw text and polls only the rendered cards. The server drops unquoted words under four characters, and the list shows 24 cards a page. Galaxy supports a quoted `name:` filter that could narrow the list to an exact title before falling back to a partial match. Failure: create `QC`, then 24 newer workflows; opening or deleting `QC` by name times out. `A: QC` fails the same way.
2. **P1, test isolation, `test_workflow_sharing.py`.** The browser clicks publish the workflow directly, bypassing the `new_published_objects` guard in `WorkflowPopulator.make_public`. Failure: against an external Galaxy with `GALAXY_TEST_SKIP_IF_REQUIRES_NEW_PUBLISHED_OBJECTS=1`, the test publishes anyway.
3. **P2, flakiness, `test_workflow_invocation_details.py`.** Both Report tests wait for elements inside `GenericHistoryItem`, which `GenericItem.vue` mounts only after its wrapper intersects the viewport. Failure: a viewport short enough that the output row starts below the visible part of the report.
4. **P2, flakiness, `navigates_galaxy.py`.** The completion wait is inside the Save click, which returns while the error confirmation is open. `test_change_datatype` confirms separately and waits only for the dialog to close. Failure (rated likely, not certain): the reload after the save overwrites the test's next edit.
5. **P2, coverage, `test_workflow_management.py`.** The Download test compares the `href` and fetches it from Python. Failure: a card click handler calls `preventDefault()` on the link and the test still passes.

</details>
