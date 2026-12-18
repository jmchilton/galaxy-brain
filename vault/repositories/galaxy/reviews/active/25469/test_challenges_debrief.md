# Test challenges: galaxy#25469

- Profile: gx_test_challenger
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: `97a262bf6792a41b0e7e9a2698364c6cdce85f34`

The four new tests in `test/unit/util/test_utils.py` are sound: right layer, no mocks, and each can fail. The bigger question is whether the `scheme` argument they cover should exist.

## What was run

`pytest test/unit/util/test_utils.py -k build_url` in a scratch copy, Python 3.12:

| Change to `build_url` | Result |
| --- | --- |
| PR as submitted | 4 pass |
| Fix reverted | https, ftp and invalid-scheme tests fail with `AttributeError: can't set attribute`; the default-scheme case passes |
| Scheme always replaced, ignoring the `"http"` sentinel | default-scheme case fails |
| Scheme assertion removed | invalid-scheme test fails |

The default-scheme case passes without the fix, as it should: it protects existing callers that pass `https://` base URLs.

## Challenges

- **Implementation-only or silly?** No. They check returned URLs and the rejection.
- **Mocks?** None.
- **API, integration or E2E instead?** Not possible. No caller in Galaxy passes `scheme`, so nothing above the unit layer reaches the changed line.
- **Is the tested behavior needed?** Doubtful. Callers of `build_url` (`url_get`, `common_util.py`, `repository_dependency_manager.py`, `deprecate_repositories_without_metadata.py`) pass only `pathspec` and `params`. Any `scheme` other than `"http"` has crashed since the function was added (`06b9737e093`, 2016), so no working code can depend on it.
- **Structure:** `test_build_url_scheme` branches on `scheme is None`, so it is two tests in one.

Not tested: `scheme="http"` with an `https://` base URL returns an `https://` URL, because `"http"` means "not given". The PR description calls this intentional.

## Test plan

1. Preferred: remove `scheme` from `build_url` and drop the four tests with it.
2. If `scheme` stays: keep all the cases, and move the default-scheme case into its own test.
3. No API, integration or E2E tests needed.

## Noted, not a finding

`port` has no callers in Galaxy either, and has an old bug: `build_url("http://example.org/base", port=8080)` returns `http://example.org:8080//base`. The PR doesn't touch it.
