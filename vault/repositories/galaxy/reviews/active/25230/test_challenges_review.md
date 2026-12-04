# Test challenges review — #25230

- Profile: gx_test_challenger
- Model: Claude Opus 5.5 · Effort: medium
- Reviewed commit: `a4de347fb43a3a0465bcdb7936ce81096799f3ad`
- Debrief: [test_challenges_debrief.md](test_challenges_debrief.md)

Verdict: tests are appropriately scoped for a ~113-line fix. Unit layer is the right one (Podman not available in CI). New tests pass (8/8); against origin/dev's resolver exactly one test goes red, the template-format test, which is the real regression test. Extracting the pure `parse_docker_images_output` helper is a good design move. Two minor findings.

## P3 1 — Resolution-cache test checks an implementation detail unrelated to the fix

`test_list_docker_cached_mulled_images_uses_resolution_cache` passes on origin/dev and seeds the cache via the private literal key `"galaxy.tool_util.deps.container_resolvers.mulled:cached_images"`, so it couples to the cache-key string rather than behavior and adds coverage only. Drop it, or make it behavioral: call `list_docker_cached_mulled_images` twice with one `ResolutionCache` and assert `check_output` ran once and both results match.

## P3 2 — Sibling `docker images --format json` consumer still Docker-only (outside test scope)

`DockerContainer.__cache_from_file_command` in `lib/galaxy/tool_util/deps/container_classes.py` still uses `build_docker_images_command(truncate=False, format="json")`, and `LOAD_CACHED_IMAGE_COMMAND_TEMPLATE` parses Docker NDJSON (`Repository`/`Tag`/`ID`). Under Podman it hits the same breakage this PR fixes (string lines of the JSON array raise uncaught `AttributeError`; otherwise the cached tarball is reloaded every job). Consider moving it to a Go template too (e.g. `{{.Repository}}:{{.Tag}} {{.ID}}`) so `DOCKER_IMAGES_LIST_FORMAT`-style output is the single contract; or note it as follow-up. Flagged for the bug reviewer/verifier to confirm; optional for this PR.
