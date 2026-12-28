Screenshots successfully obtained.

The branch changes no client code, so these record what the new tests exercise on `release_26.2`. They come from a Playwright run of `test_published_workflows.py` at `d7af0650dd1` and are in `screenshots/`.

| File | Test | Shows |
| --- | --- | --- |
| `public_workflow_preview.png` | `test_run_from_preview_and_import` | A second user's view of the public workflow preview, with Import and Run enabled. |
| `public_workflow_run_before_import.png` | `test_run_from_preview_and_import` | The run form the preview's Run button opens, before the user imports from it. |
| `public_workflow_preview_import_message.png` | `test_import_from_preview` | The message page the Import button opens in a new tab. |
| `public_workflow_preview_anonymous.png` | `test_preview_import_requires_login` | The same preview for an anonymous visitor, with Import and Run disabled. |

The run used a prebuilt client from a sibling worktree, not this worktree's Vite server; see the implementation debrief.
