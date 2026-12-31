Screenshots successfully obtained.

Taken on Playwright by `test_open_step_and_connection_menu_with_enter`. The Selenium shot looks the same. The file is in `screenshots/`, which isn't committed.

| File | Shows |
| --- | --- |
| `workflow_editor_step_focused.png` | The step "2: first_cat" focused, with a ring around the whole step |

- The ring is 3px and a lighter blue than the step's border, with a gap between them. It is the clearest ring of the three #25631 branches.
- The connection points on the step's sides lie on top of the ring.

Not captured: the open connection menu, and the focus in the step's settings. `workflow_editor_connection_simple` shows neither, and no visible change from this branch, so it isn't included.
