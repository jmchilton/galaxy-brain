# Review: reviewed finding exclusions pilot (`tool_security_review_spec_exclusions`)

Branch `tool_security_review_spec_exclusions` (local, not pushed), worktree `~/tool_security/analyser_excl`, on `ba8027050de`. Commits after the review: `869eace9a25` (baseline CLI tests), `ae5e2bc4d51` (mechanism), `67dfcc10627` (stock file with 52 entries, and the no-stale test). A foreground normal review subagent read the first version of the branch. It used `REVIEW_FOCUS.md` and focused on whether an entry can hide more than its finding, side effects on other checks, id and version matching, and how the format fits the patch database.

**What I acted on.** I took all four should-fixes and most nits.

- **Narrowed what can be excluded.** Only a vulnerability finding whose values can't close quotes (`closes` empty, `needs_closer` false) is excludable (`exclusions.excludable`). The first version kept an excluded finding's quote closers for the stray-quote check of other values, and skipped the value's own characters. The reviewer showed that this skip is unsound when one value is written at several sites. They also showed that excluding a capability finding (`tool-sanitize-off`, `capability-pipe-to-shell`) half-applies or weakens other checks. Dropping both removes the `claimed`/self-closer logic from `find_violations`, which is now unchanged from the base. An exclusion can then no longer remove a closer, so no check of another value weakens. All 52 stock entries are excludable: low or medium, no closes.
- **Stock entries apply only to Galaxy's own tool files.** These are files under `tools/`, `lib/galaxy/tools/` or `lib/galaxy/datatypes/`, and not from the Tool Shed (`stock_tool_path`, `stock_tool`). A local tool that reuses a stock id and version gets no exclusions. The CLI uses the same path test.
- **Merged sites.** The stock no-stale test now counts places (`line` + `more_lines`). It fails when an entry matches more places than were reviewed. `REVIEWED_PLACES` lists the one merged finding (`MAF_To_Fasta1`, 2 places). The docs no longer overclaim.
- **Nits taken:**
  - Galaxy loads the stock file in `from_config` and doesn't start if it is broken.
  - Names (`tool_id`, `version`, `rule`, `location`, `expr`) refuse surrounding whitespace.
  - `expr` is compared directly.
  - The CLI prints no "None" version.
  - Three stock reasons are reworded: the cellxgene backticks, hgv_sift (now says only what was checked), and the export URI (no longer depends on the `assert`).
  - The docs on `when_unsure` and on the CLI versus Tool Shed checkouts are fixed.
  - The trivial default-exclusions test is replaced by a stock-path test.

**After the review**, John changed `reviewers` twice (2026-11-29, through the coordinator). The final shape:
- The list is optional and for tracking only. An empty or missing list is valid, and nothing depends on it.
- Each item is `{human: <GitHub login>, model: <optional>}`. `model` names the model and effort the person ran for the review. No other keys are allowed.
- Since no person has signed off yet, the 52 stock entries carry no reviewers. The file's header says they were drafted with Opus 5.5 High Effort.
- The model, output, docs and tests follow.

**What I didn't act on:**
- Runtime "exclude none if an entry matches more than one finding" (should-fix 1a). The no-stale test covers this for the stock file. At runtime it would silently drop a valid exclusion where two sites were both reviewed. Pinning by `expanded_sha256` is the patch-database answer.
- Indexing `for_tool` by tool: not needed at 52 entries. Do it with the patch database loader.
- Dropping the trivial path assertion in `test_the_stock_file_ships_with_the_package_and_is_valid`: harmless.

The reviewer couldn't run tests: its shell failed partway. I ran them after the changes:
- 1570 security unit tests pass. That covers `test/unit/tool_util/security`, `test_security_review.py` and `test_security_review_datasets.py`.
- The mechanism commit's tests pass on their own (183).
- All 6116 tests of `test_security_review_spec.py` pass, run alone.

## Details

The reviewer's findings, condensed:

### Should-fix
1. **An entry can hide new sites.** A vulnerability finding's identity is `(rule, location, source, context)`, and `Report.add` merges an alike new site into it: `more_lines` grows and `expr` stays. The "exactly one finding" stock test passes, and the new site is hidden. Capability findings merge on `(rule, location, expr)`, which is worse. The suggested fixes were runtime refusal of multi-matches, a stock snapshot of the sites, and a docs fix. *Taken:* the site count in the stock test, the docs, and capabilities made non-excludable.
2. **Stock entries match any local tool with the same bare id and version.** *Taken:* stock entries now apply by file location.
3. **Excluding some capability findings changes other checks or half-applies.**
   - `tool-sanitize-off` flips `sanitized` in `_no_plain_value` and `patterns`.
   - `capability-pipe-to-shell` drops `UNCHECKABLE_LETTERS_ARE_CODE` while its location stays unchecked.
   - `template-reflection` is coherent only if the reviewer vouches for it.
   - *Taken:* capability findings can't be excluded.
4. **The self-closer skip is unsound when a value is written at more than one site**, because `writes` doesn't track sites. The suggestion was to not exclude findings with `closes` or `needs_closer`. *Taken.*

### Nits
- Broken backticks in the cellxgene reasons. *Taken.*
- The URI reason leans on an `assert` that `python -O` strips (`args[1]` still raises). *Taken.*
- The docs overclaimed refusal for a broken stock file under `when_unsure: log`. *Taken:* startup now fails.
- The CLI vs runtime difference for Tool Shed checkouts. *Taken:* both use the path test.
- A broken stock file was only found lazily. *Taken.*
- `None` printed as the version. *Taken.*
- `finding.expr or ""` can never match. *Taken.*
- Whitespace in names silently never matches. *Taken.*
- `for_tool` scans every entry. *Not taken.*
- Two trivial tests. *Partly taken.*
- Python 3.8 importability: looks fine, but not run, since no 3.8 interpreter is present.

### Focus questions (reviewer's verdicts, before the fixes)
1. **Hiding more than its finding:** yes, through merged sites and capability merges. *Now:* the site count in the stock test, and capabilities aren't excludable.
2. **Weakening other checks:**
   - Vulnerability exclusions with closers were conservative except for the multi-site skip.
   - Capability exclusions were half coherent.
   - *Now:* neither can be excluded, and `find_violations` is unchanged.
3. **Id and version:**
   - Strict strings, the "1.0.0" default the same in CLI and runtime, and Tool Shed guids never matching were all fine.
   - Local tools reusing a stock id was a gap. *Now:* closed.
4. **Patch database:** the entry format holds. The database still needs:
   - pinning by `expanded_sha256`, which also closes the merge gap;
   - a rule mapping a guid to the database's key;
   - lint that `tool_id`/`version` equal the patch's;
   - a cross-file duplicate check;
   - a decision on capability-finding exclusions;
   - an index by tool.
