# Component - Container Resolvers and Mulled Images

Document how Galaxy turns a tool's requirements into a container image.

Cover:

- **Resolver chain.** `ContainerRegistry` in `lib/galaxy/tool_util/deps/containers.py`: default order, admin config, and per-destination `container_resolvers` overrides. The explicit, cached mulled, remote mulled and build resolvers in `deps/container_resolvers/`.
- **Naming.** Conda targets, single-package names, mulled v1/v2 hashes, and the tag grammar (version, conda build, build number, platform suffix).
- **Selection.** Tag listing, sorting and picking in `deps/mulled/util.py` (`find_remote_mulled_name` and helpers), how it is shared with the recommender (`deps/mulled/recommend.py`), and how cached-image matching differs.
- **Platforms.** Which side decides the platform: build (`mulled_build.py`), resolution (`target_platform`, if #25497 merges), and the container runtime.
- **Caches.** `ResolutionCache` per request versus the persistent `mulled_resolution_cache`, what each stores, keys and expiry.

Leave out volumes, `require_container` enforcement and runner integration (the pending Component - Tool Containers request, `tool_containers_volumes_and_enforcement.md`), and Conda dependency resolution.

## Why

#25497 makes platform part of image matching across every mulled resolver, and its author lists several follow-ups in the same code. No research note covers this area; the pending Tool Containers request explicitly excludes image lookup.

## Requested by

- vault/repositories/galaxy/reviews/active/25497: learning review needed a baseline of mulled tag selection, resolver order and resolution caching.
