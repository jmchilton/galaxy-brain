# Initial review: galaxyproject/galaxy#25469

- Profile: default
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: 97a262bf6792a41b0e7e9a2698364c6cdce85f34

## Verdict

Correct and safe for existing callers, but it repairs a parameter that has never worked and that nothing uses. Prefer deleting `scheme`. No P1s.

## Findings

### P2 1: Remove the unused `scheme` parameter instead of repairing it

`build_url` gained `scheme` in 06b9737e093 (2016) with the same broken assignment, so every value other than `"http"` has raised since then. No caller in the tree passes `scheme`, and a history search for `build_url(...scheme=` finds only the function's own signature. The PR names no caller that needs it.

`galaxy.util` also ships as the `galaxy-util` package, but outside callers couldn't have used the override either. Local clones of planemo, pulsar, ephemeris, galaxy-tool-util, gxformat2 and foundry don't use `build_url` at all.

Suggested fix, with the base URL's own scheme still validated:

```diff
--- a/lib/galaxy/util/__init__.py
+++ b/lib/galaxy/util/__init__.py
-def build_url(base_url, port=80, scheme="http", pathspec=None, params=None, doseq=False):
+def build_url(base_url, port=80, pathspec=None, params=None, doseq=False):
     if params is None:
         params = {}
     if pathspec is None:
         pathspec = []
     parsed_url = urlparse(base_url)
-    if scheme != "http":
-        parsed_url = parsed_url._replace(scheme=scheme)
     assert parsed_url.scheme in ("http", "https", "ftp"), f"Invalid URL scheme: {parsed_url.scheme}"
```

Delete `test_build_url_scheme`, and either drop `test_build_url_rejects_invalid_scheme` or have it call `util.build_url("bogus://example.org")`. In-tree callers pass `pathspec` and `params` by keyword, so the signature change is safe here.

### P3 1: If `scheme` stays, an explicit `scheme="http"` is silently ignored

Only applies if P2 1 is declined. `build_url("https://example.org/base", scheme="http")` returns `https://example.org/base`, while `https` and `ftp` do override. The PR description keeps `"http"` as a sentinel so callers with `https://` base URLs are unaffected. Defaulting to `scheme=None` and checking `if scheme is not None` keeps that behavior and makes every explicit value work. Add an `https` to `http` test case.

## Checked

- Reproduced on `origin/dev`: `scheme="https"` raises `AttributeError("can't set attribute")`. On the PR head it returns `https://example.org/base`.
- The 4 new tests pass on the PR head (Python 3.11, throwaway venv). The full `test_utils.py` run claimed in the PR was not repeated.
- Existing callers (`url_get`, `tool_shed/common_util.py`, `repository_dependency_manager.py`, `deprecate_repositories_without_metadata.py`) never pass `scheme`, so they take the unchanged path.
- `_replace` is the documented `namedtuple` API, so the fix itself is idiomatic.
- CI: 24 GitHub Actions runs on this commit are `action_required`, so the main suites have not run yet.
