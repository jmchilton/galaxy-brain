Run via gpt-6.3-astra at none effort.

Codex raised three findings and I acted on two: the TRS run-form tests now also check the imported workflow's TRS tool id, and the two logged-in import tests share one setup helper. Its P1, that the TRS tests never assert a rendered run form, is left as a known limit.

Not acted on:

- **P1, TRS run-form tests pass without a rendered run page.** Confirmed, and the same finding as the last round. The Dockstore workflow's tools are not installed on test servers, so the page shows a "cannot be executed" alert that has no test hook, and adding one is a client change. A real fix needs a TRS-served workflow built from local tools, which is new fixture infrastructure. The public workflow test does assert a rendered run form.

<details>
<summary>Full review and triage</summary>

Reviewed at `9b3d147f673` against `origin/release_26.2`. Codex's sandbox could not run commands on this host, so the diff and the surrounding code were pasted into the prompt; it also read `release_26.2` sources from GitHub. It did not run either browser backend.

1. **P1, CONFIRMED, not fixed.** `test/integration_selenium/test_trs_import.py`, `_import_workflow_to_run_form`: the helper waits for the `/workflows/run` URL and checks the import through the API. If the run page's data request failed or hung, both tests would still pass.
2. **P2, CONFIRMED, fixed.** Same helper: it checked `trs_version_id` but not which tool was imported, so a regression resolving the id to another Dockstore workflow with a `v0.4` version would pass. It now asserts `source_metadata["trs_tool_id"]` as well. Both tests pass with the new assertion.
3. **P3, CONFIRMED, fixed.** `lib/galaxy_test/selenium/test_published_workflows.py`: the two logged-in import tests repeated the login, id snapshot and preview navigation. They now share `_preview_workflow_1_as_user2()`, which returns the ids the user already had.

Nothing refuted.
</details>
