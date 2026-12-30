Run via gpt-6.3-astra at none effort.

# Codex review

Codex raised two version-bound findings on the re-scoped commit. I acted on one: `galaxy-tool-util-models` now carries `>=26.0`.

Not acted on:

- **`galaxy-schema` has no lower bound.** Confirmed: `populators.py:92` imports `CreateDataLandingPayload` from `galaxy.schema.fetch_data`, which `release_25.0` lacks. No package bounds `galaxy-schema`, and the `galaxy-tool-util` and `galaxy-util` lines beside it have the same gap. Left for John.

Codex's read-only sandbox refused every local command on this host. It was given the diff inline, read the rest from GitHub, and ran no installs. It was told to treat #25541 as applied. It reviewed `dc92076e95a`; the head is now `72d6fe79828`.

<details>
<summary>Details</summary>

Coverage note: "Static review through GitHub at the requested commit, including comparisons with Galaxy v25.0.0 and v25.1.0 and gxformat2 0.23.0 and 0.24.0. The local sandbox failed to initialize and the escalation request was rejected, so clean installation and runtime imports were not executed. The separate celery fix and optional driver dependency were treated as specified." 98 files read.

- P2, version-bound, `packages/test_base/setup.cfg:19`, "Unbounded galaxy-tool-util-models permits versions missing the sample_sheet module". `populators.py:119` imports `SampleSheetColumnDefinitions` from `galaxy.tool_util_models.sample_sheet`, absent in v25.1.0. `packages/schema` and `packages/tool_util` already require `>=26.0`. Confidence: certain. **Confirmed and fixed**: `release_25.1` has no `sample_sheet` module, and upstream `ad3ea80e749` set `>=26.0` in the other dependents.
- P2, version-bound, `packages/test_base/setup.cfg:17`, "Unbounded galaxy-schema permits releases missing required landing payloads". Suggested a minimum of 25.1. Confidence: certain. **Confirmed, not acted on**, as above.

</details>
