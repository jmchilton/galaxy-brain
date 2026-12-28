# Vega 6 upgrade viability (#25109)

Investigated 2026-12-09 against local merge `4a36c006ddd` (PR head + `origin/dev`, vega resolves 6.4.0).

## Verdict

**Viable and cheap, but not as #25109 alone.** Bumping only `vega` breaks client unit tests: CI `client-unit-test` fails, and so does a local run. Bump `vega` 6.4, `vega-lite` 6.5 and `vega-embed` 7.4 together and everything works: our charts render, type-check passes once one tsconfig `paths` entry is added, and the full vitest suite passes.

Galaxy barely depends on v5-specific syntax. The real coupling is BarChart's use of vega-lite's internal compiled names. The upgrade changes one thing users can see: vega-lite 6's larger default chart size, which affects user-authored Page specs that set no height.

**Recommendation:** close #25109 and replace it with one combined bump PR (work list below). Don't pin or ignore the major. Vega 6 is the maintained line, and the bump is small.

## Evidence

### 1. Peer deps / coherence

- The PR pairs vega 6.4.0 with vega-lite 5.21.0, whose peer is `vega ^5.24.0`, and vega-embed 6.26.0, whose peer is `vega ^5.21.0`. Neither peer is satisfied.
- vega-lite 5's CJS `main` (`build/vega-lite.js`) does `require("vega")`. vega 6 is ESM-only and has top-level await, so the require throws `ERR_REQUIRE_ASYNC_MODULE`.
  - The Vite browser build takes vega-lite's `module` field, so `build-client` passes in CI.
  - vitest/Node takes the CJS path. CI `client-unit-test` fails 2 files: `src/entry/analysis/published-routes.test.ts` and `src/components/User/DiskUsage/Visualizations/HistoryStorageOverview.test.ts`. Both fail with that error, reproduced locally.
- The PR alone is therefore **not coherent and not mergeable**.
- Matching versions (`npm view`):
  - vega-lite 6.x has peer `vega ^6.0.0`; 6.5.0 needs `^6.4.0`.
  - vega-embed 7.x has peers `vega: *` and `vega-lite: *`.
  - Latest: vega 6.4.0, vega-lite 6.5.0, vega-embed 7.4.1.
- Breaking changes, from GitHub release notes:
  - **vega 6.0**: ESM only. Nothing else breaking.
  - **vega 6.2**: native fetch; old compatibility libraries and map files dropped.
  - **vega 6.3/6.4**: behavior tweaks.
    - Legend and title alignment changed.
    - Canvas and SVG roots now use `vertical-align: bottom`, a layout shift of about 6px.
    - Ordinal scales with continuous schemes now honor `range.count`.
    - Expression codegen disallows more object properties (`then`, quoted keys).
  - **vega-lite 6.0**:
    - ESM only.
    - Updated to vega 6.
    - `feat!: change default continuous size` (#9566 / issue #7464): defaults went from 200×200 to 400×300, as in Altair and the VL API.
    - No schema property removals are listed for 6.0–6.5.
  - **vega-embed 7.0**:
    - ESM only.
    - Default renderer is now SVG. This doesn't affect us, because we pass `renderer: "svg"`.
    - Uses Vega/VL 6.
  - **vega-embed 7.4**: finalizes container charts when they are removed from the DOM. VegaWrapper also calls `finalize()`, which is harmless.

### 2. Duplicate vega instance

`pnpm why vega` and `node_modules/.pnpm` show **one** `vega@6.4.0` in both the PR config and the combined config. Because vega-embed and formatters.ts use the same vega instance, the `expressionFunction("bytesToString")` registration is visible to embed. The runtime check confirms that the axis labels render.

In the PR config, older helpers are left resolved beside vega 6: vega-expression 5.1.1, vega-util 1.17.2, vega-interpreter 1.0.5 and vega-themes 2.15. The combined config resolves single current versions: vega-expression 6.2.2, vega-util 2.1.3, vega-interpreter 2.3.2, vega-themes 3.0.0 and vega-tooltip 1.1.1.

### 3. Runtime render

The unit tests mock vega-embed, so they don't exercise rendering. Instead, a scratch script was bundled with esbuild using `module`-first resolution, which is what Vite does. It compiles the real specs with vega-lite, then runs `new vega.View(vega.parse(..), {renderer:"none"})`, `runAsync()` and `toSVG()`.

| Spec | PR (vega 6 + VL 5 + embed 6) | Combined (vega 6 + VL 6 + embed 7) |
|---|---|---|
| DiskUsage BarChart (params selection, `bytesToString` labelExpr) | OK | OK |
| BarChart API: `view.scale("color")`, `view.data("data_0")`, write to `barSelection_store`, `addSignalListener("barSelection")` | OK, listener fires `{"id":["b"]}` | OK, identical |
| Invocation aggregate bar (legend labelExpr with regex literal) | OK | OK, identical SVG size |
| Invocation boxplot + jitter layer | OK | OK |
| Markdown editor template (VL v5 `$schema`, no height) | OK, plot 200px tall | OK, **plot 300px tall** |
| Raw Vega v5 spec (signal expr in axis) | OK | OK, identical |

In plain Node (no bundler), the PR config cannot even import vega-lite, because of the same `ERR_REQUIRE_ASYNC_MODULE` error.

### 4. Our API surface / "old syntax" dependence

- `VegaWrapper.vue` uses `embed(el, spec, {renderer:"svg"})`, `result.view`, `view.finalize()`, `view.width().runAsync()` and the type imports `View` and `VisualizationSpec`. All of these are unchanged in v6/v7.
- `formatters.ts` calls `vega.expressionFunction(...)`. It is still exported and is now typed in vega-typings 2.3, so the `(vega as any)` cast is unneeded.
- `BarChart.vue` is the real coupling. It reads vega-lite's **internal compiled names**: dataset `data_0`, selection store `barSelection_store` and the signal `barSelection`, and it hand-writes the store tuple format `{fields:[{field,type:"E"}],values}`. These still work on VL 6.5 (verified above), but they are not public API and could break in a future VL minor.
- `WorkflowInvocationMetrics.vue`: two VL specs with `$schema` v5, which compile identically on VL 6.
- `MarkdownVega.vue` is the user-facing surface. It renders ```` ```vega ```` fences from Pages/Markdown (`lib/galaxy/managers/_markdown_directives.py` allows the `vega` fence). It JSON-parses the user's spec, forces `width:"container"` and passes the spec to VegaWrapper, so **stored user specs, both VL and raw Vega, are passed through**.
  - VL 6 still accepts v5 specs, and no schema removals are listed.
  - vega-embed only *warns* when the `$schema` major mismatches. The warnings are `The input spec uses Vega-Lite v5, but the current version of Vega-Lite is v6.5.0` (embed.js:2721) and the compiled-Vega equivalent (embed.js:2832). Neither throws.
  - Visible change: user VL specs with no explicit `height` grow from 200 to 300px. Width is forced to the container, so it doesn't change.
- `client/src/components/Markdown/Editor/templates.yml` has two Vega templates with VL v5 `$schema`.
- Neither `lib/` nor `config/` generates vega specs. No in-tree visualization plugin bundles vega; plugins are installed from npm separately.

### 5. Build / type / tests

| Check | PR config | Combined config |
|---|---|---|
| `vue-tsc --noEmit` | pass | **fails**: TS2307 `Cannot find module 'vega-embed'` (×7) |
| ...with tsconfig `paths` `"vega-embed": ["./node_modules/vega-embed/build/module"]` | n/a | pass |
| vitest: VegaWrapper, DiskUsage, Markdown/Sections, published-routes | 1 file fails (TLA require); CI fails 2 | pass (27 files / 125 tests) |
| full vitest | CI: 2 failed / 770 passed | **793 files passed, 6845 tests passed** |
| eslint on touched files | — | 0 errors (pre-existing warnings only) |
| `build-production` (Vite) | CI `build-client` passes | pass (exit 0, about 2 min including plugin staging) |

The TS2307 failure happens because `client/tsconfig.json` sets `"resolvePackageJsonExports": false`. vega-embed 7 declares types only under `exports`; it has no top-level `types` or `main` field. A `paths` alias is the minimal fix, and it follows the existing `vite` and fontawesome aliases. Flipping that flag would be a separate, wider change.

## Work list (combined bump PR)

1. `client/package.json`: `vega ^6.4.0`, `vega-lite ^6.5.0`, `vega-embed ^7.4.1`. Regenerate `pnpm-lock.yaml` with pnpm 10.33, about 200 lockfile lines. **XS**
2. `client/tsconfig.json`: add a `paths` entry for `vega-embed`. 1 line. **XS**
3. Bump `$schema` to `vega-lite/v6.json` so our own charts don't log embed version warnings: BarChart.vue, WorkflowInvocationMetrics.vue (×2) and templates.yml (×2). 5 lines. **XS**
4. Optional: drop the `(vega as any)` cast in `formatters.ts`. vega-typings now declares `expressionFunction`, and `vue-tsc` passes without the cast. **XS**
5. Release note: Page vega charts without an explicit `height` render taller (VL 6 default 300px, was 200px), and stored v5 specs log a console warning but still render. Optionally, MarkdownVega could default `height` to keep the old look. **XS**
6. Manual smoke test in a browser: Storage Dashboard bar chart (selection, legend click, byte axis labels), invocation metrics tab, and a Page with a vega block. **S**
7. Follow-up, optional: stop split bumps from recurring. `.github/dependabot.yml` has no npm entry today, so #25109 came from default security updates. An npm entry for `/client` with `open-pull-requests-limit: 0` (as the uv entry does), plus a `groups` entry with `applies-to: security-updates` and the pattern `vega*`, would bump the family together. **XS**, out of scope for the bump.

Total: under 15 hand-edited lines plus the lockfile. The risk is low; the only user-visible change is the default height.
