# Thermo review: galaxyproject/galaxy#25497

- Profile: `thermo_review`
- Model: Claude Opus 5.6
- Effort: medium
- Reviewed commit: `bd433667f41bc0a161c21643bf8d7c6a952b2f62` (merge base `7fdab552eab`)
- Code read, not run. One read-only Quay API query was made to size P1 1.

Paths below are relative to `lib/galaxy/tool_util/deps/`.

## Assessment

Splitting the platform suffix off in `parse_tag` is the right root-cause fix, and putting remote filtering in `find_remote_mulled_name` puts it in the right layer. The structure around that needs work. Platform filtering runs over a whole repository before anything is selected, the platform vocabulary is a second copy of one already in `mulled_build.py`, and the Quay tag document is fetched and cached twice. Most of this can be fixed by deleting code.

`mulled/util.py` grows from about 600 to 849 lines and `container_resolvers/mulled.py` reaches 946. Neither crosses 1000, but P2 1 would move the new platform code out of `util.py`.

## Findings

### P1 1: Platform filtering inspects every tag in the repository before selecting one

`mulled/util.py`, `filter_tags_for_platform` and `find_remote_mulled_name`

`find_remote_mulled_name` passes all of a repository's tags to `filter_tags_for_platform`, then picks the one matching the requested version. Filtering makes one sequential manifest request per unsuffixed tag, so the request count follows the repository's history rather than the number of candidates. `biocontainers/samtools` currently lists 142 tags, all unsuffixed: resolving `samtools 1.17` can make up to 142 manifest requests to choose among a few builds.

Caching does not contain this. `quay_manifest_platforms` returns `None` without caching for a manifest that is not a manifest list, which is the normal case for older single-architecture images. Those tags are requested again on every resolution that misses the resolved-name cache.

Suggested restructuring: select first, inspect second. Order the tags that match the version, then return the first one that supports the target platform.

```python
candidates = matching_single_package_tags(tags, target.version)  # pure, ordered
tag = next((t for t in candidates if tag_supports_platform(t, ...)), None)
```

This turns the bulk filter into a per-tag predicate, usually needs one manifest request, and keeps selection pure. The `allow_newest_fallback` path works the same way over the full newest-first list. Cache the "not a manifest list" answer as well.

### P2 1: Platform mappings duplicate `mulled_build.py`

`mulled/util.py` lines 56-104; `mulled/mulled_build.py` lines 79-107 and 237-244

- `MACHINE_TO_DOCKER_PLATFORM` has the same entries in both files.
- `DOCKER_PLATFORM_TAG_SUFFIXES` is the inverse of `docker_platform_tag_suffix`.
- `host_docker_platform` repeats the machine lookup inside `docker_platform_tag_suffix`.
- `mulled_build.py` already has a `DockerPlatform` `Literal`; the new code uses plain `str`.

The PR lists consolidation as a possible next step, but this PR is what introduces the second copy. The builder writes these suffixes and the resolver reads them, so the two must agree. `mulled_build.py` already imports from `util.py`, so sharing them creates no import cycle.

Move the type, the maps, host detection, and both suffix directions into a small `mulled/platforms.py` used by both sides. The three alias tables and the module-level loop that fills `DOCKER_PLATFORM_ALIASES` could then become one normalizing function.

### P2 2: Unrecognized `target_platform` values are accepted silently

`mulled/util.py`, `resolve_target_platform`

An unrecognized value is lowercased and returned. A typo such as `linux/amd46` matches no suffix or manifest, so the resolver finds no verified image and gives no reason. `linux/arm64/v8`, a valid Docker spelling, has the same problem because it is not normalized to `linux/arm64`.

The setting is new, so nothing relies on lenient handling. Raise an error when the resolver is constructed, as `docker_platform_to_conda_subdir` does for the builder, and pass a `DockerPlatform` from there on. The repeated `resolve_target_platform` calls in lower layers can then go.

### P2 3: The Quay tag document is fetched and cached twice

`mulled/util.py`, `mulled_tags_for`, `quay_tag_metadata_cached`, `_platform_cache`, `_cache_get`, `_cache_set`

`mulled_tags_for` calls `quay_versions`, which fetches the repository document and keeps only the tag names. `filter_tags_for_platform` then fetches the same document through `quay_tag_metadata_cached` for the digests. They use separate caches with separate expiry clocks, so names and digests can come from different snapshots. A tag missing from the second is treated as "unknown platform".

Cache the tag-to-metadata mapping once and have `mulled_tags_for` derive its names from it. That removes `quay_tag_metadata_cached`, a request per lookup, and the mismatch. The PR also lists this as a next step, but the second fetch is new here.

Manifest platforms are keyed by digest and cannot change, so they do not need the 300-second expiry.

### P2 4: The resolved-name cache key omits the platform when it is defaulted

`container_resolvers/mulled.py`, `targets_to_mulled_name`

The key includes the platform only when `target_platform` was set explicitly, which is why the function carries both `explicit_target_platform` and `target_platform`. The result depends on the resolved platform either way:

- amd64 and arm64 hosts sharing a persistent cache, for example the database-backed one, can read each other's image names.
- Wrong-architecture names cached before the upgrade are still returned until they expire.

Always put the resolved platform in the key. This fixes both cases and removes the extra variable and the conditional suffix.

### P2 5: Whether platforms are verified depends on whether a cache was passed

`mulled/util.py`, `filter_tags_for_platform`; `mulled/recommend.py`

Manifest inspection runs only when `resolution_cache is not None`, and the `namespace` and `image` arguments are optional even though both callers in `lib/` pass them. A cache argument should affect cost, not the answer. Without one, unsuffixed tags are accepted for any platform, which contradicts the docstring's "acceptable on linux/amd64 only".

The recommender is the caller this affects. It passes no cache and no platform, so:

- Fully pinned and single-package recommendations are filtered by suffix for whichever machine runs the recommender. A tool author on an arm64 Mac can be given an `-arm64` image for a shared tool.
- `_recommend_multi`'s partially pinned path and `_candidate_versions` call `mulled_tags_for` directly and get no filtering. `_candidate_versions` also still uses `split_tag`, so a tag like `1.0-arm64` yields the version `1.0-arm64`.

Make `namespace` and `image` required, and make verification an explicit choice. Apply the host default in the resolvers, where "host" has meaning, and require a platform in `find_remote_mulled_name`. The PR defers an explicit recommender platform, but the recommender's behavior already changes here; passing `linux/amd64` would keep it independent of the machine.

### P2 6: Version-level preference is implemented outside the sort order, so remote and cached selection disagree

`mulled/util.py`, `select_single_package_tag`, `select_mulled_v2_tag`, `parse_tag`; `container_resolvers/mulled.py`, `find_best_matching_cached_image`

The preference for `0.2.7` over `0.2.7--h3be2455_12` is an extra loop in each remote selector. `parse_tag` still gives bare tags build number -1 and comments that any build "will be considered newer". Cached selection uses that order, so with both images cached it picks the build tag while remote resolution picks the bare one. An unversioned remote request also still picks the build tag.

If the preference is intended, express it once in the `version_sorted` key and update the `parse_tag` comment. Both extra loops then disappear and the cached and remote paths agree. If cached images should keep the old order, say so in a comment.

If the loops stay, the `base_tag == version_hash or` test in the second `select_mulled_v2_tag` loop can never be true and should go.

### P3 1: The cached-image platform check is repeated in all three branches

`container_resolvers/mulled.py`, `find_best_matching_cached_image`

The same `if not _cached_image_matches_platform(...): continue` is added to the single, v2, and v1 loops. Filter once before branching:

```python
cached_images = [i for i in cached_images if i.platform in (None, target_platform)]
```

This leaves the three loops as they were and removes the helper. Keep its comment about unsuffixed images on this line.

### P3 2: `PARSED_TAG.platform` has no production reader

`mulled/util.py`

`parse_tag` now records the platform, but only a test reads it. `filter_tags_for_platform`, `_tag_version`, and both selectors call `split_platform_suffix` again on the raw strings. Either use the parsed value in selection or drop the field.

### P3 3: Duplicated section header in the tests

`test/unit/tool_util/mulled/test_mulled_util.py`

The `find_remote_mulled_name (network faked)` header appears twice, with one new ngmlr test after the second and the rest before it. Keep one header and group the ngmlr tests.

## Suggested order

P1 1, P2 3, and P2 5 touch the same functions and are easiest to do together. P2 1 and P2 2 form a second change. P2 4 and P3 1 are small and independent.
