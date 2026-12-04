# Initial review: galaxy#25230 Fix docker images parsing for Podman in mulled resolver

- Profile: default
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: a4de347fb43a3a0465bcdb7936ce81096799f3ad (base `origin/dev`)

## Verdict

Small, sound fix. Moving the `docker images` output format and its parser into `docker_util` next to `build_docker_images_command` is the right home and leaves a reusable pair (`DOCKER_IMAGES_LIST_FORMAT` + `parse_docker_images_output`). The Go template is also more portable than `--format json`, which Docker only gained in 23.x; `--format '{{...}}'` on `docker images` dates back to Docker 1.8. No blockers; three minor findings.

Note: `origin/dev` contains `d65ed7ddc33` (this change) immediately followed by its revert `61f37ef5820`, both 2026-12-04 by the author — apparently an accidental direct push. Net effect on dev is zero, so the PR diff is still the full change; just worth knowing when reading history.

## Findings

### P3 1 — `repo:<none>` entries survive the dangling filter

`parse_docker_images_output` drops only lines starting with `<none>`. Images that keep a repository but lose their tag (re-pulled tag moved to a new image; Podman also shows `<none>` as the tag for digest-only pulls) render as `quay.io/biocontainers/samtools:<none>`. Those pass the filter, pass `get_filter` (prefix + two slashes), and `identifier_to_cached_target` builds a `CachedMulledImageSingleTarget` with version `"<none>"`. In `find_best_matching_cached_image` a single unversioned requirement (`not target.version`) matches any cached image with the right package name, so the resolver can return the identifier `quay.io/biocontainers/samtools:<none>`, which is not runnable.

Docker's old JSON path had the same hole (`Tag == "<none>"` is truthy), so not a regression, but the new helper's docstring claims dangling images are dropped and this is the place to do it.

Fix: drop any line whose repository or tag is `<none>`, e.g. `if line and "<none>" not in line.split(":")[-1] and not line.startswith("<none>")`, or simply `"<none>" not in line`. Add a `quay.io/biocontainers/samtools:<none>` line to `DOCKER_IMAGES_OUTPUT` in the test.

### P3 2 — Sibling `docker images --format json` parser in `container_classes.py` has the same Podman problem (optional / follow-up)

`DockerContainer.__cache_from_file_command` (`lib/galaxy/tool_util/deps/container_classes.py:584`) still builds `build_docker_images_command(truncate=False, format="json", ...)` and `LOAD_CACHED_IMAGE_COMMAND_TEMPLATE` (line ~44) parses it line by line with `json.loads` and `Repository`/`Tag`/`ID` keys. Under Podman the output is a pretty-printed JSON array, so every line fails to parse, `found` stays false and the cached tarball is re-loaded on every job. Not broken, but the same root cause, and the PR's comment on `DOCKER_IMAGES_LIST_FORMAT` explicitly warns against `"json"` while the other caller in the same package still uses it. Untouched code, so optional; could be a follow-up using a template such as `{{.Repository}}:{{.Tag}} {{.ID}}` (and a check that the ID comparison against the tar's `repositories` entry is meaningful for current Docker/Podman at all).

### P3 3 — Tests: prefer existing resolver test module and real resolver call path

- The new file `test/unit/tool_util/test_docker_images_listing.py` duplicates the setup style of `test/unit/tool_util/test_container_resolution.py`, which already tests `CachedMulledDockerContainerResolver` with `mocker`. One test there that patches `subprocess.check_output` with Podman-style template output (including a duplicate and a `<none>` line) and calls `CachedMulledDockerContainerResolver(...).resolve(...)` would cover the whole fix through the public path, rather than calling `list_docker_cached_mulled_images` directly.
- `test_list_docker_cached_mulled_images_returns_empty_when_command_fails` and `test_list_docker_cached_mulled_images_uses_resolution_cache` exercise pre-existing behavior unrelated to the Podman fix; fine to keep but not needed for this change.
- The parametrized `test_parse_docker_images_output` is a reasonable red/green unit test for the new helper; no objection.

## Checked, no finding

- Command building still goes through `build_docker_images_command` / `command_shell`, so `docker_cmd`/`host` handling is unchanged (this caller already passed `sudo=False` and no host before the PR).
- Only two `docker images` callers exist in `lib/` (mulled resolver and `container_classes`); singularity paths list cache directories, not `docker images`.
- Imports are at module top; `json` import removed from `mulled.py` with its last use.
- Order-preserving dedup via `dict.fromkeys` is fine; `version_sorted` re-sorts afterwards anyway.
- Tests not run locally (no `.venv` in the worktree).
