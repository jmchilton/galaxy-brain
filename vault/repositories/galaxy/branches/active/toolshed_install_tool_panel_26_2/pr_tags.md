- `kind/bug`
- `area/UI-UX`
- `area/admin`

`area/admin` is for Admin > Install and Uninstall, where the fix is triggered; the labeler misses it because the components live under `client/src/components/Toolshed/`.

Labeler would apply `area/UI-UX`, `area/testing` and `area/testing/selenium`. The testing labels are for the reworked `test_admin_toolshed` and its helpers, which aren't central to the change. `area/toolshed` is left off: it is for the Tool Shed application, which this doesn't touch.
