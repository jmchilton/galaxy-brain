# PR #25109 initial review (default profile)

- Profile: default (`_shared/reviewers/default.md`)
- Model: Claude Opus 5.5, effort: low
- Reviewed commit: PR head `a0ca9518280bb63d1e98199cf36a4534e0600284`; effective change read from local merge `4a36c006ddd` (origin/dev merged, lockfile regenerated, resolves vega 6.4.0)
- Change: `client/package.json` `vega` `^5.30.0` -> `^6.2.0` plus lockfile (vega-* subpackages to new majors, vega-util 2.x)

## Verdict

Not mergeable as-is. Bumping `vega` alone to 6 while keeping `vega-lite@5.21.0` and `vega-embed@6.26.0` (both peer `vega ^5`) breaks the client unit suite and, per CI, the storage dashboard chart. Needs a coordinated vega / vega-lite / vega-embed major bump (or close in favor of one).

## Findings

### P1 1 — vega-lite 5 cannot load vega 6; client unit tests fail

`vega-lite@5.21.0`'s CJS build does `require("vega")`; vega 6 is ESM-only with top-level await. PR CI `client-unit-test` (run 45641024756) fails two files at import time:

```
FAIL src/components/User/DiskUsage/Visualizations/HistoryStorageOverview.test.ts
FAIL src/entry/analysis/published-routes.test.ts
Error: require() cannot be used on an ESM graph with top-level await.
  From .../vega-lite@5.21.0_vega@6.2.0/.../vega-lite/build/vega-lite.js
  Requiring .../vega@6.2.0/.../vega/build/vega.module.js
 ❯ vega-embed/build/vega-embed.module.js:12:31
 ❯ src/components/Common/VegaWrapper.vue:13:1
 ❯ src/components/User/DiskUsage/Visualizations/Charts/BarChart.vue:10:1
```

Every vega consumer goes through `VegaWrapper.vue` -> `vega-embed` -> `vega-lite` (BarChart, `WorkflowInvocationMetrics.vue`, `MarkdownVega.vue`), so the whole chart surface is exposed. Lockfile confirms the split graph: `vega-lite@5.21.0(vega@6.4.0)` still pins `vega-util 1.17.2`, `vega-expression 5.1.1`, `vega-event-selector 3.0.1` alongside vega 6's `vega-util 2.1.3` / `vega-expression 6.2.2` / `vega-event-selector 4.0.0`. `pnpm install` warns about the unmet `vega ^5` peers.

Fix: bump together — `vega-lite` to 6.x and `vega-embed` to 7.x (both peer vega 6) — and re-check `formatters.ts` (`vega.expressionFunction`) and `BarChart.vue` (`View.scale/data/addSignalListener`) against vega 6 types. Otherwise close/ignore this Dependabot PR (e.g. `@dependabot ignore this major version`) until a coordinated bump lands.

### P1 2 — Storage dashboard bar chart does not render (Playwright)

PR CI `Playwright tests / Test (3.11, 0)` (run 45641024954) fails only `test_history_storage.py::TestHistoryStorage::test_delete_dataset_from_storage_view`: timeout waiting for `[data-description='chart history top datasets by size'] [aria-roledescription='bar'][aria-label*='big']`. That selector targets the vega-rendered bars of `BarChart.vue` — the same component in P1 1's import chain — so the browser build also fails to draw the chart. Not confirmed locally (worktree has no `node_modules`; dev runs of this workflow were all cancelled/in progress at review time), but the coincidence with P1 1 makes a flake unlikely. Same fix as P1 1; the coordinated bump should be verified against this test.

## Notes

- Unit tests that render charts mock `vega-embed` (`VegaWrapper.test.ts`, `BarChart.test.ts`), so they pass and give no signal on the upgrade; only tests importing the real chain without the mock (above) caught it.
- No security concerns.
