# Debrief

Recommendation: post, unassigned. Small, but it is a regression with a clear cause and a small fix. Prepared 2027-01-01 against `dev` `83f14d24a3d`.

## Reproduced

With real mouse and keyboard input in Chromium ([`options_panel_probe.py`](options_panel_probe.py)), logged in, against the `selenium_activity_bar_tests` dev server. That branch changes only selectors and inert attributes in the Activity Bar components. One page load, reopening Options before each step:

| Step | Stock | `settings` registered with `setSpecialPanelActivityIds` |
|---|---|---|
| Add a comment (twice) | Attributes | Options stays |
| Save | Attributes | Options stays |
| Undo | Attributes | Options stays |

Picking the comment tool without drawing leaves Options open. An earlier run also lost Options on two comments and a save.

Some earlier probe runs timed out loading the editor while the host was overloaded. They say nothing about the bug.

## What changed from the raw draft

- **Regression, since 26.1.** #22141 (`be951385e0f`) moved the badge and tooltip into the default activities. In 26.0 the list changed only with access to custom tools.
- **Partly fixed already.** `58cb2d53fb4`, in the same PR, fixed this for Best Practices. The proposal extends that fix.

## Not verified

- 26.0 and 26.1 were read, not run.
- Notifications in the editor: same cause by reading, not run.

## Duplicates

None found in GitHub searches for the activity bar, the Options panel and the store's names.

## Review

One round. It confirmed the cause, the 26.1 version and that there is no duplicate. It corrected the picture, and added that each registration replaces the whole list and that `notifications` and `admin` should be registered only while available.

Left over: with that condition, a saved Notifications panel may still be replaced on page load before the config arrives, as it is today.
