# Initial review: galaxyproject/galaxy#25497

- Profile: `default` (`_shared/reviewers/default.md`)
- Model: Claude Opus 5.6, effort medium
- Reviewed commit: `bd433667f41bc0a161c21643bf8d7c6a952b2f62` (merge base `7fdab552eab`)

The bug is real and the diagnosis is right. Against live quay.io, the merge base resolves `ngmlr 0.2.7` and `bcftools 1.24` to `-arm64` tags for an amd64 host; the PR resolves both to the multi-arch version tag. The suffix parsing alone would not be enough, because the unsuffixed `h84a7dbf_12` (arm64 only) still sorts above `h3be2455_12` (amd64), so some platform check or version-tag preference is needed. The problems are in how the check is applied: to every tag, with a strict host-architecture default, and with a preference that also picks superseded legacy images.

## Findings

### P1 1: Every resolution inspects the manifest of every tag in the repository

`filter_tags_for_platform` runs before version matching (`util.py`, `find_remote_mulled_name`), so it sends one sequential manifest GET for each unsuffixed tag, whatever version was requested. `quay_manifest_platforms` returns `None` for ordinary single-platform manifests without caching that, and those are most biocontainers tags.

Measured against live quay.io:

| Lookup | Requests on merge base | Requests on PR |
| --- | --- | --- |
| `ngmlr 0.2.7` | 1 | 27 (10.4 s) |
| `ngmlr 0.2.7` again, same `ResolutionCache` | not measured | 22 (8.8 s) |

By tag count, one lookup makes 142 manifest calls for `samtools`, 100 for `multiqc` and 86 for `bcftools`. A live run of ten lookups, five at a time, had finished only the first after 110 s.

The resolved-name cache hides this for repeat lookups of a name that resolved (1 hour by default). It does not help for unresolved names, which matters on arm64 (P1 2). If the manifest endpoint stalls, each call can wait up to the 12 s timeout. More calls also make rate limiting likelier, and errors are not neutral: on amd64 an unverified tag is kept, on other platforms it is dropped.

The tag list is also fetched twice, since `mulled_tags_for` and `quay_tag_metadata_cached` request the same URL and cache it separately.

Suggested fix: match suffix and version (or version hash) first, then check manifests of the matching candidates in preference order and stop at the first compatible one. That is a handful of requests at most. Cache the "not a manifest list" answer too, and share one tag-metadata fetch. Digests are immutable, so manifest results need no 300 s expiry.

### P1 2: arm64 Galaxy hosts, including Apple Silicon, stop resolving most biocontainers

The target defaults to the Galaxy host's architecture, and on anything but amd64 a tag without a manifest list is dropped. Most existing tags are single amd64 images. With target `linux/arm64`, live tag data gives:

| Request | Merge base | PR |
| --- | --- | --- |
| `samtools 1.24` | `1.24--h9dcdb79_1` | none |
| `multiqc 1.35` | `1.35--pyhdfd78af_2` | none |
| `bwa 0.7.19` | `0.7.19--h577a1d6_1` | none |
| `samtools 1.6` + `bwa 0.7.17` (mulled-v2) | `1476e745...-2` | none |

`platform.machine()` is `arm64` on Apple Silicon, where Docker Desktop can run these amd64 images under emulation. An arm64 web host sending jobs to amd64 nodes is affected the same way. The PR lists heterogeneous destinations as a limitation, but not that the default removes containers that resolve today. The only way out is `target_platform`, which is undocumented (P2 2).

Suggested fix: prefer images for the target, but when no native one matches the requested version, fall back to the amd64 or unverified tag as before. Strict filtering could apply only when an admin sets `target_platform`.

### P1 3: mypy errors fail CI

The 3.11 and 3.15 jobs fail on the same mypy errors. `util.py:351` passes `namespace` and `image` as `str | None` to `quay_manifest_platforms`, because the earlier check is carried by the `metadata_available` boolean and mypy cannot narrow from it. The tests also fail at `test_container_resolution.py:240` and `:245` (`CachedTarget` has no common `version`) and `test_mulled_util.py:181` (`FakeSession` is not a `Session`). Making `namespace` and `image` required fixes the first; both callers already pass them.

### P2 1: Preferring the version-level tag selects old, superseded images

`select_single_package_tag` takes any bare version tag before build tags. For the new multi-arch images the bare tag is the manifest list, but older bare tags are the original build, which later builds replaced. A comment in `parse_tag` still states the old rule: "Any matching image:version combination with a build number will be considered newer."

For amd64, live tag data gives:

| Request | Merge base | PR |
| --- | --- | --- |
| `python 3.8.0` | `3.8.0--2` (Jul 2025) | `3.8.0` (Jan 2021) |
| `python 3.9` | `3.9--1` (Jun 2021) | `3.9` (Dec 2020) |
| `samtools 0.1.16` | `0.1.16--2` (Jul 2025) | `0.1.16` (Jan 2021) |
| `samtools 1.2` | `1.2--1` (Jul 2025) | `1.2` (Feb 2020) |

`select_mulled_v2_tag` has the same preference for a bare version hash. I found no affected mulled-v2 repository in the two I checked.

The bare multi-arch tag also moves when a new build is published, so a recorded container id no longer identifies the build, and a cached Singularity image under that name is not refreshed. The author raises this in the PR discussion.

Suggested fix: prefer the bare tag only when its manifest is a verified multi-platform list; otherwise keep newest-build ordering. Alternatively drop the preference, since platform filtering already selects `0.2.7--h3be2455_12` correctly, and that name is build-specific.

### P2 2: `target_platform` is undocumented and accepts any value

It is a new resolver option, but neither `doc/source/admin/container_resolvers.rst` ("Parameters") nor `container_resolvers.yml.sample` mentions it. `resolve_target_platform` returns unknown values unchanged, so `linux-amd64`, or the common Docker spelling `linux/arm64/v8`, matches no platform. For `linux/arm64/v8` I confirmed that even unverified tags are all dropped, so the admin sees tools without containers and no error.

Suggested fix: document the option, accept `linux/arm64/v8` as arm64, and raise an error for unsupported values when the resolver is loaded.

### P2 3: The recommender can still return an arm64-only image on amd64

Manifests are checked only when a `resolution_cache` is passed, and `recommend.py` passes none. For amd64 with `allow_newest_fallback=True`, unversioned `ngmlr` returns `0.2.7--h84a7dbf_12`, whose manifest list contains only arm64. `_recommend_multi` and `_resolve_versions` also use `mulled_tags_for` directly, so they apply no platform filtering, not even by suffix.

Suggested fix: after P1 1 the check is cheap enough not to depend on a cache. Run it whenever namespace and image are known, and use the same selection path for the partially pinned case.

### P3 1: Platform tables duplicate those in `mulled_build.py`

`MACHINE_TO_DOCKER_PLATFORM` is copied from `mulled_build.py`, and `DOCKER_PLATFORM_TAG_SUFFIXES` restates `docker_platform_tag_suffix` in the opposite direction. `mulled_build.py` already imports from `util.py`, so the tables, the `DockerPlatform` literal and the suffix conversion can live in `util.py`. Typing `target_platform` as `DockerPlatform` would also support the validation in P2 2. The PR lists this as a possible next step; it is small enough to do here.

### P3 2: The persistent name cache omits the platform when it is the default

`targets_to_mulled_name` adds the platform to its cache key only when `target_platform` is set. The default varies by host, so hosts of different architectures sharing a database-backed cache can read each other's result. Always including the resolved platform fixes that, and stops `-arm64` names cached before an upgrade from being reused until they expire.

## Checked, no finding

- `parse_tag` gives the right build number for suffixed tags. Its new field is last and has a default, and `quay_versions` keeps its return shape.
- `mulled_build_channel` compares raw tags, so the parsing change does not affect it.
- Cached images with a suffix for another platform are skipped. Unsuffixed cached images are not inspected, which the PR states as a limitation.
- Explicit `<container>` requirements do not use this path and behave as before.

## Tests

The new tests replace both quay functions with fakes in which every digest is a manifest list or unknown, so they show neither the request count (P1 1) nor a legacy bare tag beside newer builds (P2 1). Those two cases are worth adding with the fixes. `test_mulled_docker_resolver_passes_target_platform` only checks that an argument is forwarded to a mock.

## How this was checked

Selections compare the merge base's `util.py` with the PR's on live quay.io tag lists. For the tables in P1 2 and P2 1, manifest lists were fetched live, and tags with a non-null `size` were treated as single manifests without a request; a direct check of one such `samtools` tag agreed. The namespace-listing step was skipped in all runs. The Apple Silicon effect is inferred from the arm64 result and was not run on a Mac.
