- `kind/bug`
- `area/UI-UX`
- `area/upload`

These match the labels prepared for the issue. `kind/bug` because the forms report success for an import that failed. `area/upload` because all three forms import through the fetch API; the labeler has no rule for it.

From `.github/labeler.yml`, the bot would apply `area/UI-UX`, `area/API`, `area/tool-framework`, `area/database`, `area/testing`, `area/testing/api` and `area/testing/selenium`. Only the first is central to the change: `area/API` and `area/tool-framework` come from a description in `api/tools.py`, and `area/database` from five lines in `lib/galaxy/model/store/discover.py`.
