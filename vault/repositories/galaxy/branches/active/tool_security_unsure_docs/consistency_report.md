# Consistency report: what the review is "unsure" about, across the four branches

John's criterion: "A fully documented, internally consistent account of what the review is 'unsure' about, wherever we claim that unsure results are blocked or need allowlists."

The account is now the generated section "When the review is unsure" of `doc/source/admin/tool_security_review.md` on `tool_security_unsure_docs`. This report lists every claim about unsure results found on the branches, and whether it matches the code and John's definition.

## The definition (John, 2026-11-28, binding)

For every rule the review reports, path traversal included, each place a user value reaches gets exactly one of three results:
- **a finding**;
- **clean**: a claim the review can show, that the value cannot cause that harm there;
- **unsure**: an uncheckable code, because the review cannot show it.

"Silent" is not a fourth result:
- A known gap inside a rule's scope must come out as unsure until it is fixed, never as clean.
- The review may be silent only about harms outside its stated claims.
- Those harms are listed explicitly as outside the claims, never implied clean.

The account opens with this definition. It lists the known gaps, each pinned by a spec case with a `known_gap` expectation, and it lists the harms outside the claims.

## Against the definition, in short

| Branch | Known gaps (silent in scope) | Unsure without a code (not analysed only) | Unsure with a code |
| --- | --- | --- | --- |
| B1 review and CLI | Silent gaps read as clean: no finding, no code, exit 0 | Reported as `NOTE unchecked`. Fails `--fail-on unchecked`, passes `--fail-on uncheckable`. No code, which breaks the definition (gap G0) | `NOTE` and `codes`, `--fail-on uncheckable` |
| B3 per-job check | Silent gaps read as clean: values are checked against no findings, and jobs run | Treated as unsure: the strict check, so jobs with plain values run | Every job refused (at the defaults) |
| B4 refusal after patching | Clean: jobs run | Ignored: only findings refuse | Ignored: only findings refuse. A failed review runs |

So:
- Every branch reads the silent known gaps (all but G0) as clean, as the definition forbids. Closing them is analyser work on the spec branch (S1 to S7 below).
- Branch 3 treats both strengths of unsure as unsure.
- Branch 4 treats no unsure result as unsure. That is the gap John's "allowlist for unsure or unhandled findings" names (P4.1).

## Known gaps (inventory)

Each gap is pinned on `tool_security_unsure_docs` by a spec case with `known_gap: {rule, expect, why}`:
- `review_problems` fails the case once the review gives the rule or the expected code. Closing a gap then means editing its case to expect what the review reports.
- `doc_problems` refuses a known-gap case as an example, flagged or clean, on the findings page.
- The account lists every known-gap case.

The analyser is unchanged on this branch.

| Gap | Rule scope | Case | Today | Should give |
| --- | --- | --- | --- | --- |
| G0 | every rule | `mutator_passed_on` (and every not-analysed-only template) | `NOTE unchecked`, no code | `uncheckable-not-analysed` (new) |
| G1 | `path-traversal` | `gap_read_operand` | A user-named file read by a program whose file handling the review does not model: nothing | `uncheckable-file-operand` (new), or a `path-traversal` finding |
| G2 | `path-traversal` | `gap_write_option` | A user-named file written through an option (`sort -o`): nothing | Same as G1 |
| G3 | `template-file-io` | `gap_os_path` | `os.path.isfile`/`getsize` and the like: nothing. `os.path` counts as a module that only computes | `template-file-io` (medium, like `os.stat`) |
| G4 | `template-model-access` | `gap_dataset_model` | `.dataset` and `.history` of an input: no `template-model-access` | `template-model-access` |
| G5 | `capability-environment` | `gap_env_dump` | `env`, `export -p`, `declare -p` and `set` with no arguments: nothing (only `printenv` is known) | `capability-environment` |
| G6 | `capability-obfuscation` | `gap_base64_blob` | A long base64 word: nothing. Words are cut at a length below the blob pattern's minimum, so only the hex-escape form can match | `capability-obfuscation` |
| G7 | `capability-pipe-to-shell` | `gap_process_substitution` | `bash <(echo "... '$word'")`: nothing, so the value is not unsure either | `capability-pipe-to-shell` |
| G8 | `nested-interpreter` | `gap_pipe_to_interpreter` | A value in text piped into `python`: nothing | `nested-interpreter` |
| G9 | `capability-pipe-to-shell` | `gap_here_string` | `sh <<< "echo '$word'"` (and here-documents into a shell): nothing | `capability-pipe-to-shell` |
| G10 | `capability-privilege` | `gap_setuid` | `chmod u+s`: nothing (programs are known, `chmod` modes are not) | `capability-privilege` |

**Also found and fixed in the docs** (descriptions that claimed what the review does not flag):
- `rules.DESCRIPTIONS[template-file-io]` named `os.path`. It now names `os.stat`.
- `rules.DESCRIPTIONS[template-model-access]` named `.dataset`. It is dropped.
- Both are G3 and G4.
- The `template-import` text listed `os.path` as compute-only without saying it inspects files. It now says so, pointing at G3.

**Every backticked shape in a rule description is now pinned.** `claims` in `finding_docs.yml` maps each shape to a case whose tool or doc shows it and whose review reports the rule. `doc_problems` requires the map to match the description exactly. Ten new spec tools cover the shapes no case showed.

**Not checked this way:** the shapes named in the uncheckable codes' descriptions (`chr()`, a decoder, `re.sub`, ...). Follow-up.

**The coordinator's head-read fix was already done.** The fix was to make the findings page's server-injection and uncheckable-template-code fixes stop using a user-named-file read as their clean "after". The findings-docs review had replaced `head_in_job` with `dataset_first_line_in_job` (`head -n 1 '$input'`, a data input) before the merge. No case named `head_in_job` remains. The shape now lives on as known gap G1.

**Probed, and outside the claims rather than gaps:**
- `python -c 'import socket ...'`: what a program does inside;
- a plain `chmod` without setuid or setgid;
- `/root` as a path.

**Probed and found flagged:**
- `wget`, `nc`, `ssh`, `scp`, `rsync`, `ftp`, `telnet`, `aws`, `gsutil` and `conda`;
- `at`, `tmux`, `setsid` and `disown`;
- `su`, `doas` and `setcap`;
- `/etc/shadow`, `.aws`, `/proc/self/environ`, `.netrc`, `.bash_history` and `galaxy.ini`;
- `/dev/udp`;
- `globals()` and `__class__`;
- `os.environ.get`;
- `(...) &`;
- `tee`.

## Outside the review's claims (now listed in the account)

- What a program or script the job runs does with its input. That covers the tool's own script files, the programs it calls, and `-c`/`-e` code beyond the values written into it.
- A tool misusing a data input it declares, such as running a dataset as a program, or reading paths listed inside a dataset.
- Values Galaxy sets itself: dataset paths, the job directories, and the job parameters of Galaxy's own tools.
- The content of packages and container images, and what the job environment allows beyond what the templates name.
- Resource use: long runs, memory, disk.
- Harm across tools: a value one tool writes into an output that another tool reads.
- What the Python of a `<code>` file or of `dynamic_options` does. The review reports only that it runs (`tool-code-file`).

## Analyser changes for the spec branch (`tool_security_review_spec`), with blast radius

**How the corpus was measured.** The analyser of this branch was run over `~/tool_security/corpus`: the four repos as data, 3,703 tool files, 3,698 reviewed and 5 errors. Counts are tools.
- Today 4 of them have an uncheckable code, and 17 have an unchecked location.
- Counts for shapes in templates use the raw XML of the `command`, `configfile`, `token` and `xml` elements, with macros not expanded. They are rough upper bounds of where the shape appears. They are not new findings.

- **S1 `uncheckable-not-analysed`.** Closes G0.
  - **What it does.** `classify()` gives it for a rendered location whose reason is `parts of it were not analysed`, whether or not another code applies.
  - **Spec cases.** Pin it with `codes: [uncheckable-not-analysed]` on `mutator_passed_on`, `not_analysed_strict` and the lambda, `#include` and `template_code` cases, and add a template that does not compile.
  - **Blast radius.** 12 corpus tools gain it. All 12 have no code today.
  - **Branch 3 must decide its strength.** Keep the strict check for it (plain values run), or refuse outright. Outright refusal would refuse every job of those 12.
  - **Branch 4.** With P4.1 these 12 would be refused unless allowlisted.
- **S2 file operands (G1, G2).** Two ways to close them:
  - **(a) `uncheckable-file-operand`.** Give it to a user value written as an operand of a program outside the modelled file programs. Lower bound from the findings that name the program: 700 tools with any user value there, 383 with a text param value. As a tool-level code that would make 10 to 19% of tools unsure, and branch 3 would refuse all their jobs. **Not recommended as worded.**
  - **(b) Model the operands as paths.** Emit a checkable `path-traversal` finding (medium, data level) for a value written as a file operand. Start with the reading programs: `cat`, `head`, `tail`, `sort`, `grep`, `wc`, `cut`, `zcat`, `gzip`, `samtools`, `bgzip`, `tabix`, and the script argument of `python`, `Rscript` and `perl`. Also model output options such as `sort -o`, `-o`, `--output`.

    That gives at least 68 tools with a text param value as an operand of such a program; `python` 67, `samtools` 17, `Rscript` 11, `perl` 5 by finding. Branch 3 refuses these only from `enforce_data` on, and branch 4 only at `medium`.
  - **(c) Both.** Use (b) for the modelled programs, and an unsure code only where a value is an operand of a program the review cannot classify. This needs John's call on the definition's cost. Counted under (a).
  - **Spec cases.** Under (b), `gap_read_operand` and `gap_write_option` expect `path-traversal`.
- **S3 `os.path` calls → `template-file-io` medium.** Closes G3.
  - **What changes.** Take `os.path` off the compute-only modules, or keep it for pure functions (`join`, `basename`, `splitext`) and flag the calls that touch the filesystem (`exists`, `isfile`, `isdir`, `getsize`, `getmtime`, `islink`, `realpath`, `abspath`, `lexists`, `samefile`).
  - **Spec case.** `gap_os_path`.
  - **Blast radius.** 7 tool files and 1 macro file use such a call.
- **S4 `.dataset` and `.history` → `template-model-access`.** Closes G4.
  - **Spec case.** `gap_dataset_model`.
  - **Blast radius.** 5 tool files for `.dataset`, 3 for `.history`.
- **S5 `env`, `export -p`, `declare -p|-x` and `set` with no arguments → `capability-environment`.** Closes G5.
  - **Spec case.** `gap_env_dump`.
  - **Blast radius.** At most 1 tool file; the pattern also matched `printenv`.
- **S6 obfuscation blob.** Closes G6.
  - **What changes.** Test the base64 pattern on the full literal text of a word, not on the word cut at the shell reader's length limit.
  - **Spec case.** `gap_base64_blob`.
  - **Blast radius.** 0 tool files have a base64 word of 160 or more characters in a template.
- **S7 process substitution, here-strings and here-documents into a shell → `capability-pipe-to-shell`.** Closes G7 and G9.
  - With that, the location becomes unchecked (`it sends text to a shell to run`) and gets `uncheckable-letters-are-code`, as a pipe does.
  - **Spec cases.** `gap_process_substitution` and `gap_here_string`.
  - **Blast radius.** 0 tool files each.
- **S8 text piped into another interpreter (`python`, `perl`, `Rscript`, ...) read as its program → `nested-interpreter`.** Closes G8.
  - **Spec case.** `gap_pipe_to_interpreter`.
  - **Blast radius.** 0 tool files.
- **S9 `chmod` modes that set setuid or setgid → `capability-privilege`.** Closes G10.
  - **Spec case.** `gap_setuid`.
  - **Blast radius.** 0 tool files.
- **Text to port.**
  - The `uncheckable-letters-are-code` description: add a variable's name and a sed command. It goes to `codes.py` on the spec branch.
  - The `template-file-io` and `template-model-access` descriptions.
  - The `template-import` text.

**Read at:**
- branch 1 `tool_security_static_findings` at `9e7076ae5c8`;
- branch 3 `tool_security_runtime` at `ac59cad3390`;
- branch 4 `tool_patches_static_findings` at `152b652559c`;
- the spec branch `tool_security_review_spec`, at `jmchilton/` `e4da83767c8` and the local ref `0af45631b76`;
- the artifact page, local copy.

Branches 3 and 4 were run from `git archive` copies in the scratchpad, never from their worktrees.

## The account in one paragraph

Under the definition, unsure comes in two strengths. The review gives three answers about a template that writes a user value:
- a **finding** that a character test decides;
- an **unchecked location**, where only a check that every value is plain can vet a job;
- an **uncheckable code**, where not even that helps.

A location is unchecked for one of four reasons:
- `parts of it were not analysed`;
- `it sends text to a shell to run`;
- `a finding there is not decided by the characters of a value`;
- `it reads objects by name`.

The first two are in the report's own `unchecked_locations`. `classify()` adds the other two.

There are five codes. `classify()` gives four of them, and only to a tool with an unchecked location: `rewrites`, `template-code`, `letters-are-code` and `untraced-value`. The CLI adds `review-failed`.

Template code by itself is not unsure. The review follows `open()`, `subprocess` and `os.stat` to where their results are written.

## Claims and whether they hold

| # | Where | Claim (short) | Matches the code? |
| --- | --- | --- | --- |
| 1 | B1 `tool_security_review.md`, CLI section | The text output gives each unchecked location and uncheckable code a `NOTE` line, and `--fail-on unchecked` fails on classified locations (`uncheckable_locations`), including templates that do not compile, which pass `--fail-on uncheckable` | Yes. Checked with a template that does not compile: `NOTE unchecked command: parts of it were not analysed`, exit 0 with `uncheckable`, exit 1 with `unchecked`. |
| 2 | B1 CLI and docs | YAML and CWL tools are "not reviewed: only XML tools are analysed", and get `uncheckable-review-failed` | Matches the CLI. Galaxy disagrees: branch 3 reviews `YamlToolSource` (`reviewed_tool_source`), and branch 4 reviews any loaded source. A YAML tool is "review failed" in the CLI but reviewed in Galaxy. See P1.2. |
| 3 | B1 the "Uncheckable codes" section, generated by `docs.py` | `classify()` and the CLI give the codes only where a template writes values no character test can judge, and a template that was not analysed gets no code of its own | Yes. `classify()` returns no codes without an unchecked location (`mutator_passed_on`, `not_analysed_strict`). |
| 4 | B1 `classify.DESCRIPTIONS[LETTERS_ARE_CODE]` | Letters are code at "the program to run, text piped to a shell, or unquoted Perl or Ruby code" | Incomplete. The code also comes from a variable's name (`export_name`) and a sed command. **Fixed here** (`82604745c30`), with spec cases `sed_command_letters` and `perl_code_letters`. |
| 5 | B1 naming | `unchecked_locations` and `uncheckable_locations` | Consistent with the code but confusing; see the naming problem below the table. Now defined in the account. Renaming is P1.1. |
| 6 | B1 findings page, "Uncheckable codes" intro | Apart from `uncheckable-review-failed`, only a tool with a `NOTE unchecked` line gets a code | Yes. |
| 7 | Artifact, branch 1 card | "classify() names the reasons the review cannot decide: uncheckable-review-failed, ..." | Partly. `classify()` never returns `uncheckable-review-failed`; the CLI sets it. See A.3. |
| 8 | B3 `tool_security_review.md` "Checking jobs" (line 86) | `strict` "refuses every job of a tool none of whose values can be checked (a tool with an uncheckable code)" | **Only at `enforce_code`.** Outright refusal uses the code shapes anywhere in the tool (`_no_plain_value` → `uncheckable_reasons`, ungated by design). At `enforce_data` and `enforce_all`, a data-level finding no character test decides makes the job unsure. `job_metadata_read` gets no code from the review, runs at `enforce_code`, and has every job refused with `uncheckable-template-code` at `enforce_data` (computed with branch 3's `ToolReview.unchecked_at` and `_no_plain_value` over every spec tool; it is the only spec tool that differs). A failed comparison of values does the same at any level. See P3.1. |
| 9 | B3 `spec/docs.py` line 100, "Refusal codes" intro | "The uncheckable codes refuse every job of a tool." | Partly. The five shared codes do, unless `when_unsure: log` or `tool_security_review` is `log` or `off`. `uncheckable-strict-check-error` refuses one job whose strict check failed. `uncheckable-when-unsure` refuses every job the review cannot check. See P3.2. |
| 10 | B3 `config_schema.yml` `tool_security_review_when_unsure` | "No value counts as plain, and every job of the tool fails the strict check, when ... the templates can change values or read text the job does not carry (... `open()`, `$__app__`) ..." | True only for jobs already unsure (the sentence follows "such jobs"), but it reads as if any `open()` refuses. `dataset_content_shell_injection` (`open()`) and `subprocess_line_count` are not unsure, and their jobs are checked normally. See P3.3. |
| 11 | B3 `config_schema.yml`, same option | "letters alone can be code (a shell it pipes text into, a sed command, unquoted Perl or Ruby code)" | Yes, and more complete than branch 1's description was (see #4). |
| 12 | B3 module docstring of `security_review.py` | A job the review cannot check gets the strict check, and is refused outright for the code shapes | Yes. |
| 13 | B3 INFO log in `_log_summary` | "values written in X are not checked, <reason>" | Incomplete. It logs `report.unchecked_locations` (the report's own two reasons). The check also treats `classify.unchecked_locations()` (the other two) as unchecked, so `command_position` gets no such log line. See P3.4. |
| 14 | B3 refusal codes `not-plain-unchecked-place`, `uncheckable-*` | The descriptions match the behaviour per code | Yes. The spec branch's newer wording (#20) is not ported yet. |
| 15 | Artifact, branch 3 card | "Blocked because default enforce_code + strict refuses upload1"; "every job of Galaxy's own upload tool is refused" | **Out of date.** `upload1` is excluded from review (`review_exclusion`). The branch 3 record says the block is now functional test tools. See A.1. |
| 16 | B4 `config_schema.yml` `tool_security_refuse_static_findings` (line 1110), and the same text in `galaxy.yml.sample` line 1128 | "Uncheckable codes, unchecked locations and a review that fails refuse nothing." | Matches the code. `StaticReview.refused_rules` reads only finding severities. A failed review stores `error` and no severities, logs a warning, and its jobs run. It **contradicts John's criterion** (an allowlist for unsure or unhandled findings). See P4.1. |
| 17 | B4 `tool_security_review.md` line 76 | "Uncheckable codes, unchecked locations and a review that fails refuse nothing; a failed review is logged." | Same as #16. |
| 18 | B4 `refusal.StaticReview.refused_rules` docstring | "uncheckable codes and a failed review refuse nothing" | Same as #16. |
| 19 | Artifact, branch 4 card | "Unsure results never refuse in this design." | True of being unsure, misleading in effect. Most unsure examples are refused for a finding at `high` (the account's table). `getvar_user_name` and `template_object_reflection` (both `uncheckable-template-code`, medium findings only) and `mutator_passed_on` (not analysed, no findings) run. A tool whose review fails runs. See A.2. |
| 20 | Spec branch `codes.py`, `_no_plain_value(report, level)` | `uncheckable-untraced-value` applies wherever the value's finding is enforced, not only at the code level. `uncheckable-template-code` leaves out what `.unsanitized` reaches of the dataset's own strings and metadata, and the user object read through the sanitizer | Newer than branches 1 and 3, which have neither change. When branch 1 re-syncs, the account's descriptions follow `classify.DESCRIPTIONS` automatically. Its prose in `unsure_docs.yml` (the untraced-value shape, the per-job note) needs a look. The same refusal codes exist on the spec branch; it adds no new unsure code. |
| 21 | Spec branch CLI | The spec's `__main__` prints findings and `NOTE` lines only, with no codes, no `--fail-on` and no classification | It has no `classify()`. "Unsure" there is runtime only (`RefusalCode`). Port-back note. |
| 22 | All branches | Interactive tools, CWL tools and Galaxy's own tools are never unsure in Galaxy (left out), and the CLI still reports XML ones | Yes, on both branch 3 and branch 4 (`review_exclusion` in S''). |

**The naming problem (#5).** One word, "unchecked", names two sets:
- **The report's own set.** `Report.unchecked_locations`, the JSON `unchecked_locations` and a spec case's `unchecked_locations`. It covers only not-analysed templates and text sent to a shell.
- **The classified set.** `Classification.unchecked_locations`, the JSON `uncheckable_locations`, the `NOTE unchecked` line and `--fail-on unchecked`. It adds the other two reasons.

## Proposed changes (not made here)

### Branch 1 (for John; this branch documents the current behaviour)

- **P1.1 Naming.**
  - **Option (a).** Rename the report's own set to `unanalysed_locations`, or similar. Then call the classified set `unchecked_locations` everywhere: in JSON, in `Classification`, and in spec cases.
  - **Option (b).** Keep the names, and keep the account's definitions as the reference.
  - Option (a) changes the JSON and the spec case field, and the spec branch's `SpecCase`. It is a port-back item if chosen.
- **P1.2 YAML tools in the CLI.** Review `YamlToolSource` tools in `galaxy-tool-security-review` the way Galaxy does. Keep `not reviewed` for CWL only. Today the CLI calls YAML tools "review failed" while Galaxy reviews them.

### Branch 3 `tool_security_runtime`

- **P3.1 Doc text** (`doc/source/admin/tool_security_review.md`, the `tool_security_review_when_unsure` bullet of "Checking jobs").
  - Replace "and refuses every job of a tool none of whose values can be checked (a tool with an [uncheckable code](#uncheckable-codes))" with: "and refuses outright every such job of a tool whose templates have a shape of an [uncheckable code](#uncheckable-codes) anywhere. At `enforce_code` these are the tools the review gives a code. At `enforce_data` and `enforce_all`, or when comparing a job's values fails, a tool the review gives no code can be refused this way too (`job_metadata_read`)."
  - Alternative behaviour for John: let the outright refusal use only the codes the review would give for the enforced level. That needs a `level` on branch 1's `classify()`, and a CLI option to show it, so that the CLI and Galaxy agree.
  - Either way, pin the choice with a red job at `config: {mode: enforce_data}` on `job_metadata_read` in branch 3's `cases.yml`.
- **P3.2 Generated text** (`lib/galaxy/tool_util/security/spec/docs.py` line 100). Replace "The uncheckable codes refuse every job of a tool." with: "The five codes the review also gives (`uncheckable-review-failed` to `uncheckable-untraced-value`) refuse every job of a tool whatever its values, unless `tool_security_review_when_unsure` is `log`. `uncheckable-strict-check-error` refuses a job whose strict check failed, and `uncheckable-when-unsure` refuses every job the review cannot check." Then regenerate the section.
- **P3.3 Config text** (`config_schema.yml`, `tool_security_review_when_unsure`, and the generated `galaxy_options.rst` and `galaxy.yml.sample`).
  - Change "No value counts as plain, and every job of the tool fails the strict check, when the review failed, when the templates can change values ..." to "For such a job no value counts as plain, and the job fails the strict check, when the review failed, or when the templates anywhere in the tool can change values ...".
  - Append: "A tool whose template code the review follows, such as one that reads a dataset with ``open()`` and writes what it read, is checked like any other."
- **P3.4 Behaviour (log only)** (`lib/galaxy/tools/security_review.py`). Make `ToolReview.unchecked_locations` (line 181) return `classify.unchecked_locations(self.report)`. The INFO line then names every location the check treats as unchecked.
- **P3.6 Against the definition.** Branch 3's claims are about the jobs it "cannot check", which match the review's unchecked locations and codes. They say nothing about known gaps, and branch 3 runs those jobs as clean.
  - **Proposed text** for `tool_security_review_when_unsure` and for "Checking jobs": "Shapes the review does not handle yet (its known gaps, listed under When the review is unsure) get no finding and no code, and their jobs run as if clean."
  - **When S1 lands,** decide whether `uncheckable-not-analysed` keeps today's strict check (recommended: it is what branch 3 already does for these 12 corpus tools) or refuses outright. It should not refuse outright through `_no_plain_value`'s other evidence.
- **P3.5 Rebase onto branch 1.** Keep the generated "When the review is unsure" section. The per-job column of its table states branch 3's behaviour at its defaults.
  - Optional pin: a test in branch 3 that every example the section names has refusal codes matching its kind:
    - a tool with an uncheckable code: those codes;
    - a tool with an unchecked location and no code: `not-plain-unchecked-place`;
    - a tool with no unchecked location: the rules of its findings.

    This makes the per-job column checked, not just stated.
  - `sed_command_letters` and `perl_code_letters` need `code: uncheckable-letters-are-code` with red and green jobs there.

### Branch 4 `tool_patches_static_findings`

- **P4.1 Behaviour: an allowlist for unsure and unhandled findings** (John's criterion; design decision for John). A proposal:
  - **What the review keeps.** `StaticReview` also keeps the tool's uncheckable codes, and whether it has a classified unchecked location, from `classify()` at load.
  - **A new option, `tool_security_refuse_static_findings_unsure`.** Its values are `off`, `uncheckable` and `unchecked`. Recommended default: `uncheckable`.
    - `uncheckable` refuses a tool with an uncheckable code or a failed review. It is what `--fail-on uncheckable` fails, plus the failed review.
    - `unchecked` also refuses any tool with an unchecked location (`--fail-on unchecked`). That matters here because branch 4 has no strict per-job check to fall back on.
    - `off` is today's behaviour.
  - **A new option, `tool_security_refuse_static_findings_allowlist`.** A path to a YAML file, unset by default. Each entry names:
    - a tool, keyed like tool patches (`<owner>/<repo>/<tool_id>`, or `_local/<tool_id>`);
    - a version, or `*`;
    - the rules and uncheckable codes it allows;
    - a reason.

    A job is refused when its patched review has a finding at or above the severity, an uncheckable code, or (with `unchecked`) an unchecked location that the allowlist does not name for that tool version. A failed review refuses unless `uncheckable-review-failed` is allowed.
  - **Message and code.** For example, `[static-findings] This job was not run: the security review of this tool cannot decide it (uncheckable-template-code), and this Galaxy server does not run such tools. ...`. Keep the one `static-findings` refusal code, or add `static-findings-unsure`.
  - **Interaction with the vulnerabilities-only scope switch.** With capability findings left out, more unsure tools would run, because they are refused today only for a capability finding: `include_dataset` (`template-include`), `pipe_to_shell` (`capability-pipe-to-shell`), `reflection_bypass` (`template-reflection`) and `template_code` (`template-exec`). The unsure option matters more if that switch lands.
  - **Blast radius.** Measure it on the stock tools and on the corpus before choosing the default.
- **Against the definition.** Branch 4 reads every unsure result as clean. That is the uncheckable codes, the unchecked locations, a failed review, and the known gaps until S1 to S7 land. The config text "refuse nothing" is accurate, but it is the definition's "silent" result by design.
  - P4.1's `unchecked` value is the one that refuses every unsure result the review reports today.
  - The allowlist is also the natural home for "unhandled findings": findings at or above the severity that no tool patch clears, allowed per tool version with a reason.
- **P4.2 Text, if P4.1 is adopted.** Replace "Uncheckable codes, unchecked locations and a review that fails refuse nothing; a failed review is logged." in the doc and the config description with a description of the new option.
- **P4.3 Text, if John keeps the current behaviour.** Replace the same text with: "A tool is never refused for being unsure. Uncheckable codes, unchecked locations and a failed review refuse nothing by themselves, though most unsure tools also have a finding at `high` that refuses them (see [When the review is unsure](#when-the-review-is-unsure)). A failed review is logged, and the tool's jobs run." This also drops the semicolon.
- **P4.4 Rebase onto branch 1.** Keep the generated section. Its after-patching column states branch 4's behaviour. Update the `kinds` and `notes` of `unsure_docs.yml` with P4.1 if adopted.

### Artifact page (the coordinator owns it)

- **A.1 Branch 3 card.** Replace "Blocked because default enforce_code + strict refuses upload1" with the current blocker (functional test tools under the defaults). Drop "every job of Galaxy's own upload tool is refused", since `upload1` is now excluded from review.
- **A.2 Branch 4 card.** Replace "Unsure results never refuse in this design." with: "Being unsure never refuses a tool by itself. A tool with an uncheckable code or an unchecked location is refused only for its findings, and a tool whose review fails runs. Most unsure spec examples also have a high finding. Three do not, and there is no allowlist yet."
- **A.3 Branch 1 card.** "classify() names ... uncheckable-review-failed" becomes "classify() names ... -rewrites, -template-code, -letters-are-code, -untraced-value, and the CLI adds uncheckable-review-failed for a tool it could not review."
