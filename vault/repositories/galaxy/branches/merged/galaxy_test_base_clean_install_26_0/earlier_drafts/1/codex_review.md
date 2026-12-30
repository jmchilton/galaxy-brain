Run via gpt-6.3-astra at none effort.

# Codex review

Nothing was changed. Codex raised two findings over two runs; one is the sibling branch's fix and the other is true but matches how every Galaxy package declares its siblings.

Not acted on:

- **`galaxy.celery` still imported at module level** (run 1). Correct on this branch alone, and already fixed by [#25541](https://github.com/galaxyproject/galaxy/pull/25541). John decided these are separate branches; the record says a working clean install needs both.
- **`galaxy-schema` has no lower bound** (run 2). Confirmed: `populators.py` imports `CreateDataLandingPayload` from `galaxy.schema.fetch_data`, which `release_25.0` lacks. A resolver only picks a 25.0 `galaxy-schema` when something else pins it. Of 83 `galaxy-*` requirement lines under `packages/`, 4 carry a bound, and the `galaxy-tool-util` and `galaxy-util` lines next to this one have the same gap. Bounding one line here would be a new convention, so it is left for John.

Codex's read-only sandbox refused every local command on this host, so it read the code from GitHub and ran no installs. Run 2 was given the diff inline and told to treat #25541 as applied.

<details>
<summary>Details</summary>

## Run 1

Coverage note: "The local sandbox failed to start and escalation failed. The local HEAD was unavailable through GitHub, so I reviewed the supplied change description against GitHub source at b375db4677e. I could not verify the exact diff or run clean-install tests."

- P1, correctness, `lib/galaxy_test/base/api.py:19`, "Both packages still require galaxy-app at import time". The unconditional import of `CELERY_APP_DEFAULTS` from `galaxy.celery` requires galaxy-app. Neither package's dependency tree supplies it. Failure: install galaxy-test-base without galaxy-app; importing `galaxy_test.base.api` raises `ModuleNotFoundError` for `galaxy.celery`, and `populators` and `galaxy_test.selenium.framework` reach the same import. Confidence: certain.

## Run 2

Coverage note: "Static review through GitHub at commit 669940166008138b4bf583e355e37e9a2cb40739. Local sandbox execution and escalation failed, so clean installations and runtime imports could not be tested. Compared schema definitions against Galaxy v25.0.0 and v25.1.0 and checked gxformat2 0.24.0 exports. Treated PR #25541 as applied."

It read both `setup.cfg` files, the sibling packages' `setup.cfg` files, `packages_by_dep_dag.txt`, the root `pyproject.toml`, the pinned requirements, every module under `lib/galaxy_test/base`, and `lib/galaxy_test/selenium`.

- P2, version-bound, `packages/test_base/setup.cfg:17`, "The unbounded galaxy-schema dependency accepts releases missing required landing payloads". `populators.py:92` imports `CreateDataLandingPayload` and `CreateFileLandingPayload`; both are absent from galaxy-schema 25.0.0 and present in 25.1.0. Suggested `galaxy-schema>=25.1`. Failure: constrain `galaxy-schema==25.0.0` with the other Galaxy packages at 26.0; the requirement is satisfied but importing `populators` raises `ImportError`. Confidence: certain.

</details>
