Follow-up to 🔀 #25233 - clearer tool patch removal errors and a shorter admin page.

**Removal mismatches say what went wrong.** A removal whose path still selects something afterwards is refused. The message now says so, which points a patch writer at a path that is too broad or positional (`validator[1]` selects the next `validator` once the first is gone):

```diff
- op 0 is not idempotent
+ op 0 is not idempotent: its path still selects 1 element(s) once applied
```

Which patches apply doesn't change.

**A shorter admin page.** `doc/source/admin/tool_patches.md` goes from 1,646 to 1,192 words. ***It's for admins running a collection, not for people writing patches.*** The rules for writing patches are in the [patch file format](https://galaxyproject.github.io/tool-patches/#/docs/format) reference.

## Context

Builds on 🔀 #25233. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

`test/unit/tool_util/test_tool_patches.py` covers the message for broad and positional removal paths. A baseline commit first pins that a positional path is a mismatch.

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
