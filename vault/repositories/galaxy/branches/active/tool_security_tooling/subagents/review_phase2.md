# Review debrief: phase 2 (CLI and developer tooling)

A normal review subagent (Claude Opus 5.5, given `REVIEW_FOCUS.md` and the plan) reviewed `3ed62410396..56551e0bd6a`. It found no blockers. It ran 168 tests, ruff, black, isort and mypy, and drove the diff and chain CLIs against a scratch git repository, which confirmed two of its findings. It filed two low-severity notes in a private report, whose location went to the coordinator privately; both notes were acted on. Every should-fix item and most nits went into one commit, `5214e985d5d` ("Act on the phase 2 review"), each with a test. The git symlink tests were run red against the old code before the fix went in.

## Acted on

- **Git archives and escaping symlinks.** The `data` tar filter made the whole git side fail. `galaxy-tool-security-chain --git` crashed outright.
  - A custom filter now drops symlinks that leave the repository, and every hard link.
  - Tar errors are raised as `VcsError`.
  - The hand-written fallback for Python < 3.11.4 is gone. Those versions are refused.
- **Symlinked sibling macros.** A subdir archive lost macros symlinked from elsewhere in the repository. Such a symlink is now replaced by a copy of its target, read with `git ls-tree` / `cat-file`, following up to 8 hops. The whole revision is not archived, which keeps the cache small.
- **Macro imports stay inside the archived tree.** For git sides and chains, a tool whose `macro_paths` leave the tree is listed as an error and not reviewed. The docs no longer claim more containment than this.
- **A diff side that fails no longer reads as "cleared".**
  - A tool reviewed before whose file now fails to parse, or whose review now raises, gets the status `unreviewable` and clears nothing.
  - `--fail-on-introduced` now uses `gate_failures()`, which also fails on unreviewable tools and on new errors.
- **The refusal rule lives in one place.**
  - `assessment.refusable_rules()` delegates to `StaticReview.refused_rules()`, and `outstanding_rules` uses it.
  - In the chain, `outstanding` and `exposed` read the dispositions, and `covered` reads `refusable_rules` on the before-review.
  - A test patches `StaticReview.refused_rules` and checks that the chain follows it.
- **`--fail-on uncheckable` in the toolbox report** now includes failed reviews. A new `--fail-on error` covers unparsable tool files.
- **One scan builder.** `directory.scanned()` builds every scan entry, for both the review CLI's `--summary` and `scan_paths`. Both use `failed_assessment` with the real exception, so they count a review that raises the same way.
- **Interactive tools in the chain** are left out by their declared `tool_type` (`assessment.declared_exclusion`). A test checks that the reason string matches Galaxy's own.
- **The review cache key** now includes `ENGINE_VERSION`.
- **Nits:**
  - Tool Shed trees are keyed by full node.
  - `GitSource` takes a lock.
  - `git log` gets `--end-of-options`.
  - Empty `--installed` entries are ignored.
  - Scan paths are relative.
  - The `--summary` help says its dispositions are at `high`.
  - The summary wording no longer calls every tool "reviewed".
  - `SUMMARY_KEY` is the explicit key skipped when reading review JSON.
  - A chain revision whose review failed is unknown: it gives no `fixed_upstream`, and it counts as exposed.

## Not acted on

- **Archiving the whole git revision.** Copying symlinked files fixes the case the reviewer reproduced. An `<import>../shared/macros.xml</import>` that is not a symlink still fails outside the subdir; that is documented as a limit, and noted as an open question.
- **12-character tree names missing full-node overrides** (`TreeSource`). This is documented in the class docstring and in the developer docs; there is no warning at runtime.
- **`hg_env` versus `git_env`.** `hg_env` keeps the environment minus `HG*`, while `git_env` starts from nothing. Both are safe, and hg needs more of the environment (Python paths for the venv `hg`), so they stay different.

<details>
<summary>Full review (non-sensitive summary)</summary>

Blockers: none.

Should-fix:
1. **Git archives fail on an escaping symlink.**
   - `filter="data"` raises.
   - The diff side exits 2, and the chain `--git` crashes because only `VcsError` is caught.
   - Suggested: a wrapping filter that drops escaping links, and wrapping tar errors in `VcsError`.
2. **A subdir-only archive breaks macros symlinked from sibling directories** (confirmed: the tool showed as REMOVED with its finding CLEARED). Suggested: archive the whole revision.
3. **A diff side that fails to parse or review reads as cleared.** `--fail-on-introduced` ignores `errors_after` and `review_failed`.
4. **The chain engine recomputes the would-refuse predicate** (`_over`, and the rules list) instead of reading the dispositions or a single helper.
5. **`--fail-on uncheckable` in the report ignores failed reviews**, and errors never affect the exit code.
6. **Two scan-building paths.** `--summary` and `scan_paths` count a raising review differently, and one hand-builds the failed assessment from the error string.
7. **The chain reviews interactive and CWL tools**, which Galaxy leaves out.
8. **The review cache key lacks `ENGINE_VERSION`.**

Nits:
- Short versus full node tree keys.
- `TreeSource` 12-character names miss full-node overrides.
- `GitSource` has no lock.
- `git_commits` does not use `--end-of-options`.
- `hg_env` and `git_env` are inconsistent.
- An empty installed entry matches everything.
- An absolute `config_file` in scans.
- The `--summary` threshold is not documented.
- The "tools reviewed" wording.
- The `__` key heuristic.
- A `review_failed` revision gives `fixed_upstream` and is never exposed.

Checked and found correct:
- `finding_identity` mirrors `finding_match`, and the review-JSON conversion keeps identities.
- The `assess_tool_source` split is a good abstraction.
- Override selection by explicit changeset is right for hg, Tool Shed, git and trees, and the digest includes the changeset only when an override was used.
- Chain event derivation is correct: introduced, fixed-for-good, patch ranges, drift, and the exposure candidates.
- Tool Shed fetching:
  - names and nodes are validated;
  - fetches go through `.tmp` and a rename under a flock;
  - the installable answer is type-checked;
  - fetches are rate limited and send a generic User-Agent;
  - offline errors name what is missing;
  - hg runs with `HGRCPATH=""` and `HGPLAIN=1`.
- The toolbox report:
  - discovery and the dedupe are right;
  - a shed tool's guid is its id;
  - `--include-excluded` reviews only the tools it lists;
  - output is 0600 with `fchmod`;
  - the parallel path matches the serial one;
  - the toolbox parity test is there.
- The default review JSON is byte-identical, and the schema pins are sensible.
- The docs carry the 0600 and "don't publish" warnings, and the Vue banner is fine.

The reviewer judged the tests to assert real behaviour, and listed four untested cases. All four are now tested: git symlinks, sibling macros, the diff gate on an after-side failure, and `--fail-on` with a failed review.

</details>
