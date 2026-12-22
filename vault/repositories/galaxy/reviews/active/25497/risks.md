The code can be reverted cheaply, but two parts are closer to one-way doors: the fifth commit makes mutable version tags the image tools run in, and the new `target_platform` resolver option is something admins will write into their configuration.

<details><summary>Risk Details</summary>

- **The image behind an existing tool can change.** Where a version-level tag exists, it now wins over the newest build. That tag isn't always the newest image: `samtools:1.2` on Quay was last modified in 2020, while `samtools:1.2--1` is from 2025. An unchanged tool requiring samtools 1.2 would move to the older image.
- **Version tags are less reproducible.** `ngmlr:0.2.7` can be re-pointed when a new build is published, and the name no longer records the conda build. Servers, or nodes with separate caches, can run different builds under the same name. Reverting doesn't restore the missing build information for jobs already run.
- **Container recommendations change too.** The recommender shares this selection code, so it can now suggest version tags. If those are copied into tools, they outlast a revert.
- **`target_platform` becomes a public setting.** Its name, accepted values and per-resolver scope are hard to change once admins use it. It is undocumented here, unrecognized values are accepted without an error, and the PR plans to expose platform through job destinations later, which may call for a different shape.
- **The default platform is the Galaxy server's, not the compute node's.** An arm64 server (including Apple Silicon development machines) sending jobs to amd64 nodes, or relying on emulation, can stop resolving amd64-only images that resolve today. An amd64 server with arm64 nodes needs the new setting.
- **Resolution makes many more Quay requests.** Every unsuffixed tag is checked before the version is matched, one request at a time. samtools has 142 such tags. Results for single-platform images aren't cached, so they are requested again on each uncached lookup. Slow resolution or rate limiting is possible.
- **Behavior depends on Quay metadata being available.** Failed lookups are logged only at debug level and fall back to different rules on amd64 and other platforms, so an outage can change which image is chosen or whether one is found.
- **Backporting the first four commits carries most of the operational risk.** The host-platform default, the extra requests and the new option are all in those commits. The version-tag preference is not.

</details>

<details><summary>Risk Review Advice</summary>

The main decision is the fifth commit: should Galaxy prefer a mutable version tag over a specific build? It is separate from fixing the wrong-architecture bug, so it can be decided, or merged, on its own. The tag parsing fix in the first commit is low risk and easy to reverse.

For the rest, please consider whether the server's platform is the right default when jobs run elsewhere, whether `target_platform` is the setting we want to support long term, and whether the added Quay traffic is acceptable on a release branch.

</details>
