# Phase 2 debrief: CLI and developer tooling

Phase 2 of `plan.md` (section 4) is implemented on `tool_security_tooling`, on top of phase 1 (`3ed62410396`, itself on branch 4 `152b652559c`). The branch was not rebased. The pushed head is `5214e985d5d` on `jmchilton/tool_security_tooling`. The work was done by gx_workhorse (Claude Opus 5.5) on 2026-11-28.

## Commits

| Commit | What |
|---|---|
| `c3bed0e2624` | Baseline tests: the review CLI's default `--json`, with and without `--tool-patch-path`, is pinned byte for byte to its library definition, before the refactor. |
| `3cee3956fcc` | Assessments: `FindingModel.refs` and `finding_identity()`; `assess_tool_source` split into `tool_identity` / `reviewed_assessment` / `failed_assessment`; client API schema regenerated (two additions). |
| `672edc62183` | `galaxy-tool-security-report` (`galaxy.tools.security_report`, `scripts/tool_security_report.py`, the galaxy-app entry point); `assess_discovered_tool`; `assess_tool_file(threshold=)`. |
| `cfc7bea309a` | Directory tooling: `galaxy.tool_util.security.directory` (`scan_paths`, `summarize`, `diff_scans`, `scan_git_revision`, `load_scan`), `vcs`, `render`, review `--summary`, `galaxy-tool-security-diff`. |
| `e4e46f1e797` | `galaxy-tool-security-chain`: `chain.{model,sources,engine,__main__}`. |
| `f981fdfe9a8` | The Tool Security Review page's off-mode banner names `galaxy-tool-security-report` (phase 1 follow-up). |
| `e0d567a7c44` | Schema pins for the scan, diff, chain and toolbox report JSON formats. |
| `30bcd809e1e` | Docs: an admin section on the toolbox report, and a new `doc/source/dev/tool_security_tooling.md`. |
| `56551e0bd6a` | A report test fix: keep the tempdir patch when asking for bundled tools. |
| `5214e985d5d` | Fixes from the review (`subagents/review_phase2.md`). |

## What was built

- **`galaxy-tool-security-report -c galaxy.yml`** (galaxy-app). It writes a versioned JSON document (`galaxy-tool-security-toolbox-report` 1) of `ToolAssessment`s, the admin API's model.
  - Tools are found with `discover_tools` (confs, shed confs, data managers, bundled and hidden tools, and converters with `--converters`) and deduplicated by real path and guid.
  - Each tool goes through `assess_discovered_tool`, which patches as the eager toolbox does, applies `review_exclusion`, uses a shed tool's guid as its id, and fills in the repository and panel section.
  - Options: `--include-clean`, `--include-excluded`, `--detail`, `--severity`, `--fail-on <severity|uncheckable|advisory|error>`, `--tool-id`, `--tool-patch-path`, `--converters`, `--parallel N` (worker processes that reload the config).
  - `-o` writes the file 0600.
  - Excluded tools are not reviewed unless `--include-excluded` lists them (the phase 1 follow-up, now tested with a spy).
  - On the worktree's own config it took about 10 s for 113 tools with `--parallel 4`.
- **Directory tooling** (galaxy-tool-util):
  - `ScanDocument` (`galaxy-tool-security-scan` 1);
  - `summarize`, behind review `--summary` (JSON key `__summary__`; the default JSON is unchanged);
  - `galaxy-tool-security-diff BEFORE AFTER`. A side is a directory, `git:<repo>@<rev>[:<subdir>]`, a saved scan, or review `--json` output. Tools are matched by id and version, with the path breaking ties, and findings by `finding_identity`. A finding is `changed` when lowered or raised, and a tool is `unreviewable` when it breaks on the after side. Options: `--fail-on-introduced`, `--rule`, `--tool-id`, `--tool-patch-path`.
- **`galaxy-tool-security-chain`** (galaxy-tool-util).
  - Sources:
    - `ToolShedSource`: `hg clone -U` once, a pull only for a missing wanted changeset, `get_ordered_installable_revisions` cached for `--offline`, a rate limit, and a generic User-Agent;
    - `HgSource`;
    - `GitSource`;
    - `TreeSource`.
  - Trees are private and cached by node. Test data is left out, escaping symlinks are dropped, and git symlinks to files elsewhere in the repository are copied.
  - `build_chain` groups tools by `(id, version, expanded_sha256)`, using the C14N digest the patch database's coverage uses. Each content is reviewed once per patch digest; the revision's changeset picks per-changeset overrides. Reviews are cached on disk, keyed by content, Galaxy version, engine version and patch digest.
  - Events: `finding_introduced`, `fixed_upstream`, `patch_applies` / `patch_already_applied` / `patch_mismatch` ranges, `exposed` (checked at the installed revisions, else the installable ones, else the last), and `same_version_drift`, with a summary per tool.
  - Output: a text timeline (`C/H/M/L` counts), or `--json` (`galaxy-tool-security-chain` 1).
- **Library API for planemo:** the functions in the dev docs' table, and `render.print_{scan,summary,diff,chain}`.
- **Refusal logic stays in one place.** Every "would this be refused" question goes through `assessment.refusable_rules` → `StaticReview.refused_rules`, through the dispositions. The report's `--fail-on` and the diff's gate are explicit severity gates of the CLIs, not the refusal policy. A new `tool_security_policy` would change `refusal.py` / `assessment.py` only.

## Deviations from the plan

- **`FindingModel` gained `refs`.** That was needed for `finding_match` identity across saved scans. It is an additive field and phase 1 is unreleased, so `ASSESSMENT_FORMAT_VERSION` stays 1, the schema hash is re-pinned, and `schema.ts` is regenerated. Strictly this is client code, which the plan said phase 2 would not touch.
- **Chain rows show `C/H/M/L`**, not `H/M/L`.
- **`--fail-on-exposed`** is the chain's exit-code switch. By default it exits 0; the plan named no exit code.
- **The chain takes `--severity`** (default high) for "outstanding" and "exposed", which the plan left open.
- **Report extras:** `--tool-patch-path`, `--fail-on error`, `--verbose`.
- **`TreeSource` takes its order from `--revs`;** without it, the trees are in name order, with a note in the output.
- **Exposure candidates without installability** (git, trees) are the last revision only.
- **Git sources archive only `--path`.** Symlinked files from elsewhere are copied in, but an `<import>` path that leaves the subdir does not resolve.
- **Interactive tools in the chain** are excluded by their declared `tool_type`, since tool-util cannot build Galaxy's tool class.
- **Archived trees** reject tools that import macros from outside them.
- **No integration test:** the plan called for unit tests only.

## Tests (final state)

- **Unit, per file:**

  | File | Tests |
  |---|---|
  | `test_main` | 26 |
  | `test_assessment` | 41 |
  | `test_directory` | 32 |
  | `test_chain` | 22 |
  | `test_chain_sources` | 9 (hg from the venv, git) |
  | `test_patch_review` | 33 |
  | `test/unit/app/tools/test_tool_security_report.py` | 22 |

- **The security, patches, report, assessment and refusal suites together:** 1439 passed.
- **A wide run of `test/unit/app/tools/` and `test/unit/tool_util/` with `-x`,** before the review fixes: 2594 passed. It stopped at `test_conda_resolution.py::test_install_conda_build`, which needs the network and is unrelated. The tool_util files after it in that run were not run then.
- **Client:** vitest under node 22.20.0 passed 22 of 22 for `ToolSecurity/`; prettier and eslint are clean.
- **Lint:** ruff, black and isort are clean. mypy is clean on every new or changed module; the errors it lists are in `galaxy/tools/__init__.py` and other files this branch did not change.
- **Integration tests:** none were needed, so none were run, and the lock was never taken.

## Open questions for John

1. **`refs` on `FindingModel`:** keep `ASSESSMENT_FORMAT_VERSION` at 1 (unreleased, additive), or bump it to 2?
2. **Git sources:** archive the whole revision so that `<import>` paths outside `--path` resolve (correct, but heavy for large repositories), or keep archiving the subdir with symlinked files copied in (now)?
3. **Exposure for sources without installability:** check only the last revision (now), or every revision?
4. **Should interactive and CWL exclusion move into tool-util**, so offline tools and Galaxy share one rule, `review_exclusion`? Today the chain matches the declared type only, and a test pins the reason string to Galaxy's.
5. **The digest the patch engine checks an advisory override against** is the sha256 of `to_string()`, not C14N. The chain and coverage use C14N. Are they meant to differ? This is outside this branch.
6. **Q11 from phase 1 (a Selenium smoke test)** and the Q2 non-admin `/api/tools` assertion are still open. Phase 2 did not touch them.
