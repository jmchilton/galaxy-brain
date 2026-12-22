# Learning Galaxy - PR #25497 "Fix mulled container platform for biocontainers"

- Profile: `learning_galaxy` (`gx_reviews/reviewers/learning_galaxy.md`)
- Model: Claude Opus 5.6, effort medium
- Reviewed commit: `bd433667f41bc0a161c21643bf8d7c6a952b2f62`

Architecturally interesting: yes, narrowly. It is a bug fix, but it changes how every mulled resolver matches images: platform becomes a matching criterion, and the order in which tags are preferred changes.

## 1. Before the PR

### Resolvers are an ordered chain

A tool declares Conda-style requirements. `ContainerRegistry` asks each container resolver in turn for an image, and the first answer wins. By default, explicitly declared containers come first, then images already on the machine, then images on quay.io, then building one locally (only when Docker is available).

```mermaid
flowchart LR
    T["Tool requirements<br/>ngmlr 0.2.7"] --> E["Explicit<br/>container in tool XML"]
    E -->|none| C["Cached mulled<br/>local Docker / Singularity"]
    C -->|none| R["Remote mulled<br/>quay.io/biocontainers"]
    R -->|none| B["Build mulled<br/>locally"]
```

An admin can replace the chain for the whole server or for one job destination.

### The image name is computed, but the tag is chosen

- One requirement maps to a repository named after the package. Several map to `mulled-v2-<hash of names>`, with a hash of the versions at the start of the tag.
- Tools normally pin a version but not a Conda build. Galaxy therefore lists the repository's tags, sorts them newest first, and takes the first that matches.
- This makes **sort order the selection policy**. Anything that disturbs tag parsing changes which image runs.
- `find_remote_mulled_name` holds the remote lookup and is shared by the resolvers and the container recommender. Cached images use a separate matcher, `find_best_matching_cached_image`.

### Platform was implicit

Resolution assumed one image per version and build. Only the build side (`mulled_build.py`) knew about platforms: it leaves amd64 tags unsuffixed and adds a suffix such as `-arm64` for the others.

Bioconda now publishes several tags per build, including `-amd64` and `-arm64`. The old parser read the trailing `64` as the build number, so those tags sorted above real build 12. An amd64 server could then pick an arm64 image.

## 2. What the PR changes

### Platform joins the match

```mermaid
flowchart TD
    P["target_platform on the resolver<br/>or the Galaxy host's platform"] --> F
    L["List and sort tags<br/>suffix parsed separately"] --> F{"Platform filter"}
    F -->|"suffixed tag"| S["Compare suffix"]
    F -->|"unsuffixed tag"| M["Check Quay manifest list"]
    S --> K["Pick tag"]
    M --> K
    K --> V["1. plain version tag: 0.2.7"]
    V -->|absent| W["2. newest matching build"]
```

- **Filter, then select.** Platform filtering is a separate step between listing and picking, so the pickers need no platform argument.
- **The preferred tag changes.** A plain `0.2.7` tag now beats `0.2.7--build_12`. The plain tag can be a multi-platform manifest list, which lets the container runtime choose the right image. The cost is reproducibility: a plain tag may later point to a different build. The author keeps this in its own commit and marks it as unsuitable for backporting by default.
- **The default is where Galaxy runs, not where the job runs.** The two differ for remote or mixed-architecture clusters.
- **Per-destination platforms already have a route.** Destinations can define their own `container_resolvers`, and `target_platform` is an ordinary resolver option, so it can be set there. The PR lists a more direct destination setting as future work.

### What each path can check

| Path | Suffixed tags | Unsuffixed tags |
| --- | --- | --- |
| Remote resolver | Compared by suffix | Checked against the Quay manifest |
| Cached Docker or Singularity image | Compared by suffix | Accepted without a check |
| Recommender, single package or fully pinned | Compared by suffix | Accepted without a check, because it passes no resolution cache |
| Recommender, partly pinned packages | Not filtered | Not filtered |

All four benefit from the parsing fix. Galaxy still doesn't pass a platform to Docker or Singularity at run time.

### Two layers of caching

- `ResolutionCache` lasts for one batch of lookups. The optional `mulled_resolution_cache` persists across requests and stores both tag lists and final answers.
- Platform metadata gets its own five-minute persistent cache.
- Final answers include the platform in their key only when `target_platform` is set explicitly. With the host default, the key is unchanged, so answers cached before an upgrade stay in use until they expire.

## 3. Choices worth noticing

- **Unknown is a third state.** Manifest lookup returns a set of platforms or `None`. When tag metadata was fetched but a tag's platform is still unknown, the tag is accepted only for amd64, matching the history of unsuffixed images. When no metadata was available at all, it is accepted for every platform.
- **A tag name isn't proof of platform.** `0.2.7--h84a7dbf_12` has no suffix but is a manifest list containing only arm64. That is why the manifest check exists alongside suffix parsing.
- **Manifests are looked up by digest.** A digest names fixed content, so its platform list can't go stale. Tags can move, so tag metadata does need to expire.
- **The platform vocabulary now lives in two places.** `mulled/util.py` repeats the machine-to-platform table in `mulled_build.py`. The PR names consolidation as a next step.

## Research requests queued

- `vault/agents/gx_research/todo/container_resolvers_and_mulled_lookup.md`
