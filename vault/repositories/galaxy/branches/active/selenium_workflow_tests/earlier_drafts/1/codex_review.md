Run via gpt-6.2-sol at high effort.

# Codex review

Codex reported seven findings and I confirmed and fixed all seven; the affected tests pass again under Playwright.

Nothing was left unaddressed. Two notes on what the fixes do not cover:

- The colon-only commit on its own still has the wrong-card fallback; the fix sits in the next commit, where `_workflow_card_named` takes its final form.
- Codex could not start its sandbox, so it read the branch from GitHub at `bcdefc51b1a` and ran nothing.

<details>
<summary>Details</summary>

| # | Finding | Verdict | Fix |
|---|---|---|---|
| 1 | With a colon-free search, the only-card fallback could pick a different workflow (`Final: QC summary` for `Draft: QC summary`), including for delete. | Confirmed | The only card must contain every colon-separated part of the name. |
| 2 | Requiring exactly one exact title made a reused test user's duplicates time out, where `dev` took the first. | Confirmed | A unique exact title is still picked at once; once the list is filtered, the first exact title is taken as on `dev`. |
| 3 | `save_button_disabled` matched while a save was in flight, because the button is also disabled while loading. | Confirmed (`Index.vue`: `!hasChanges \|\| loadingWorkflow`) | The Save button carries `data-loading` while loading and the selector excludes it. |
| 4 | The runtime test could save before `build_module` rebuilt the step's tool state. | Confirmed | The test saves with the existing `save_after_node_form_changes`. |
| 5 | `workflow_editor_set_runtime_value` on a parameter already set at runtime switched it back. | Confirmed | It clicks the caret only when the field is still shown. |
| 6 | `test_download` checked only the href's suffix. | Confirmed | It compares the whole URL; the helper returns an absolute URL, since Playwright returns the attribute as written and Selenium resolves it. |
| 7 | `test_report_tab` could pass on another invocation's report for a reused user. | Confirmed | It asserts the opened page is the invocation it ran. |

Rerun after the fixes: `test_hide_output`, `test_set_parameter_at_runtime`, `test_report_tab`, `test_download`, `test_view`, both open-by-name tests, `test_workflow_delete` and `test_workflow_bookmark_and_delete_by_exact_title` passed.

</details>
