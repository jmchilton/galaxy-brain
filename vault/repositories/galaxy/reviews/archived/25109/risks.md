Profile gx_risk_assessment, Claude Opus 5.5, effort low, reviewed commit `4a36c006ddd8e30ea6c72ca776f9714c4be0b65a` (origin/dev merged into PR head `a0ca9518280`).

Mostly a two-way door (a lockfile/dependency bump reverts cleanly), but it moves Galaxy to a vega major that its pinned vega-lite 5.21 and vega-embed 6.26 don't declare support for, and Markdown/Page vega specs that users wrote could render differently.

<details><summary>Risk Details</summary>

- vega 5 to 6 is a major bump (ESM-only, changed internals). vega-lite `^5.21.0` and vega-embed `^6.26.0` peer-depend on vega ^5, so pnpm resolves an unsupported combination (`vega-embed@6.26.0(vega-lite@5.21.0(vega@6.4.0))`). Nothing about it is checked at build time.
- `formatters.ts` registers `bytesToString` via `(vega as any).expressionFunction(...)`. The `any` cast hides it from type checks if the API or module shape changed. If it fails, Disk Usage axis labels break at runtime.
- User-authored vega/vega-lite specs embedded in Pages/Reports (`MarkdownVega.vue` via `VegaWrapper.vue`) render with the new runtime. If specs rendered differently or failed, users would see it in content they already saved. That is the closest thing here to a one-way door, though a revert restores the old rendering.
- The effective version is 6.4.0 (lockfile regenerated after the merge), not 6.2.0 as the PR title says.
- Unit tests for `VegaWrapper` mock or shallow-render, so CI passing says little about real chart rendering.

</details>

<details><summary>Risk Review Advice</summary>

Decide whether to bump vega-lite (6.x) and vega-embed (7.x) together with vega, so the set matches peer ranges. That is the supported pairing and likely the real fix. Otherwise keep vega at 5.

Before merging, open the Disk Usage charts (check that byte-formatted axis labels appear), the workflow invocation metrics, and a Page with an embedded vega-lite block in a built client, and check the browser console.

</details>
