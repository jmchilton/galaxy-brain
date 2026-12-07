# Test challenges debrief — #25230

- Profile: gx_test_challenger · Model: Claude Opus 5.5 · Effort: medium
- Reviewed commit: `a4de347fb43a3a0465bcdb7936ce81096799f3ad`
- Test file: `test/unit/tool_util/test_docker_images_listing.py` (new, 8 tests incl. parametrize)

## Runs

- PR head: 8 passed (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONPATH=lib <galaxy .venv>/bin/python -m pytest --noconftest ...`; worktree has no `.venv`, main clone venv lacks libpq so conftest/pytest-postgresql had to be skipped).
- Red check (origin/dev `mulled.py` + PR `docker_util.py`): 1 failed, 7 passed. Only `test_list_docker_cached_mulled_images_uses_template_format` goes red (`'json' != '{{.Repository}}:{{.Tag}}'`). Worktree restored, clean.

## Per-test challenge

| Test | Red on dev? | Verdict |
|---|---|---|
| `test_parse_docker_images_output` (5 cases) | n/a (new function) | Keep. Pure function, behavior-level: blank lines, `<none>:<none>` drop, dedupe preserving order (Podman per-name repeats). Whitespace-only cases are marginal (caller already `.strip()`s) but cheap. |
| `test_list_docker_cached_mulled_images_uses_template_format` | yes | Keep. The real regression test: pins the portable Go template and checks end-to-end namespace filtering of the listing. Literal template string (not the constant) is the stronger contract check. |
| `test_list_docker_cached_mulled_images_returns_empty_when_command_fails` | no | Keep-ish. Pre-existing behavior, behavior-level, cheap; not tied to the fix but not harmful. |
| `test_list_docker_cached_mulled_images_uses_resolution_cache` | no | Drop (P3 1). Pre-existing behavior; seeds the cache via the private literal key `"galaxy.tool_util.deps.container_resolvers.mulled:cached_images"`, so it tests the implementation detail rather than the PR's change. A behavior version would call the function twice with one `ResolutionCache` and assert one `check_output` call. |

## Mocks

`monkeypatch.setattr(subprocess, "check_output", ...)` is the minimal seam; no SimpleNamespace/Mock objects. Fine. No restructure needed: the PR already extracted `parse_docker_images_output` as a pure helper, which is the right design move.

## Higher layers

No API/integration/E2E test is appropriate: the bug only reproduces with Podman behind `docker`, unavailable in CI. Author reports a manual containerized planemo run with docker->podman symlink. Unit layer is correct.

## Sibling path (outside test scope, flag for bug reviewer/verifier)

`container_classes.py` `__cache_from_file_command` still calls `build_docker_images_command(truncate=False, format="json")` and the embedded `LOAD_CACHED_IMAGE_COMMAND_TEMPLATE` script parses Docker NDJSON (`img.get("Repository")`, `Tag`, `ID`). Under Podman this hits the same breakage the PR fixes (JSON-string lines from the pretty-printed array raise uncaught `AttributeError`; otherwise never matches and reloads the tarball every job). Not covered by any test. Recorded as P3 2.

## Minor observations (not findings)

- Parser drops only lines starting with `<none>`; a `repo:<none>` line passes through as version `<none>`. Same as dev's JSON path (tag `"<none>"` was truthy), so not a regression.
- origin/dev has a commit + revert of this same change (`d65ed7ddc33`, `61f37ef5820`); PR head is the re-submission.
