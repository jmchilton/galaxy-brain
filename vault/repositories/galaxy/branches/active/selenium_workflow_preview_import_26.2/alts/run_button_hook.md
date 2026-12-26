`selenium_workflow_preview_import_26.2_alt_run_button_hook` is the working branch plus one commit from the E2E polish step.

That commit adds `data-description="workflow run"` to the Run button in `WorkflowPublishedButtons.vue` and points `workflows.preview_run_button` at it. The working branch instead finds the button by its `/workflows/run?id=` href and changes no client component.

It was left off the working branch because John asked for upstream's client code and only missing tests and helpers on `release_26.2`. Take it if a test hook on a release branch is acceptable; the test passed under Playwright both ways.
