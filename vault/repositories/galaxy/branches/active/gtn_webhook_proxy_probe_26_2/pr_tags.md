- `kind/bug`
- `area/webhooks`
- `area/UI-UX`

`area/webhooks` is where the fix is; `area/UI-UX` because tutorial mode is what users see broken.

Labeler would apply `area/UI-UX` (for `navigation.yml`), `area/admin` and `area/documentation` (the admin doc paragraph), and `area/testing`, `area/testing/integration` and `area/testing/selenium`. It has no rule for `area/webhooks`, so that one needs adding by hand. The admin, documentation and testing labels aren't central to the change.
