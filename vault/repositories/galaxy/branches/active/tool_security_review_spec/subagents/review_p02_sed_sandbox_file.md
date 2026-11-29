# Review debrief: P02, a sed program file read under --sandbox

I acted on every soundness finding of the review and of its re-check, folding each fix into the single P02 commit `bd900338bad` on `tool_security_review_spec_p02` (worktree `~/tool_security/analyser_p02`, from `c5f1d0174e7`, not pushed). The review found that the first version gave the sandbox credit on too little evidence; the final version credits a sed program configfile only on positive evidence. The sensitive details (constructs that could get the credit while some path ran the file without the sandbox) went to a private report, as did two pre-existing analyser gaps P02 surfaced but does not fix.

Not acted on:
- **Output of a sandboxed sed that the command then runs** (sensitive details in the private notes). It is pre-existing and holds for the `-e` credit as well: `--sandbox` limits sed, not what a later command does with the text sed writes. It is a general modelling question for the analyser, not specific to program files.
- **N1, the spec never runs a refused program.** The green jobs with an `e` or `w` program under `--sandbox -f` have no `harm: true`, because the harm test requires a green job to exit 0 and sed exits non-zero when it refuses. The order of `--sandbox` and `-f` was checked by hand with GNU sed 4.9. The red jobs (`-f` before `--sandbox`, a second unsandboxed reader) run for real and create the marker.
- **N2, the check for other templates naming the configfile is broad.** Any word equal to the name in another configfile or in an environment variable template denies the credit. This over-denies, which is conservative.
- **Over-denial in the command (nit).** Any string constant equal to the name (`#set $m = "script"`), or a `#set $p = $script` alias, denies the credit. This is also conservative.

<details>
<summary>Review (non-sensitive)</summary>

The reviewer was a general-purpose subagent (Claude Opus 5.5) working read-only with probes. It reviewed `e4d3bc87893` first, then re-checked the amended `f3564ae8772`. The final commit adds the re-check fixes.

1. **Blocker, first round: the credit was an AND over the placements the analysis saw.** A value derived from the configfile path, through `str()`, a method, a format, a join, a conditional, a capture and the like, no longer carries the path, so the analysis never saw the unsandboxed placement.
   - Done: `TemplateAnalysis.sandboxed(name)` requires that every lookup of the name in the compiled command is a bare `$name` placeholder that the analysis saw written as the `-f` operand of a sed under `--sandbox`.
   - Any other string naming the configfile denies the credit, and so does a `template-reflection` finding on the command.
2. **Should-fix: `-l`/`--line-length` takes the next word as its number unchecked, so `--sandbox` could be swallowed.** This affected the existing `-e` credit too.
   - Done: sed's `-l` forms (`-l`, `-nl`, `--line-length` and its prefixes) now take the next word as their value.
   - Done: a `--sandbox` right after a word that holds a value, an expansion or quoting gets no credit. That word can be empty, or `-l`. This is the re-check's N-S1.
3. **Should-fix: other templates and Galaxy's own copy of the file.**
   - Done: the credit is denied when an environment variable template or another configfile names the configfile, or looks a name up by a computed name.
   - Done: the credit is denied when the configfile has `filename=`, since Galaxy also links the file in under that name.
4. **Should-fix, re-check N-S2: captured helper output.** A helper's captured text can be changed before it is written. Done: a configfile path written into a capture denies the credit.
5. **Checked and sound:**
   - `#if` and `#for` around the flag or around the readers.
   - A second sed after `|`, `;` or `&`.
   - The path given to another command, or inside `$(...)`, backticks, `sh -c`, or a heredoc.
   - Comments.
   - `-f` given twice, including `-f p --sandbox -f p`.
   - Wrappers (`env`, `timeout`, `xargs`, `find -exec`).
   - `-s`, `-n`, `-i` and `-E` mixed in.
   - `--sandbox -- -f`, which fails in sed and is therefore safe.
   - `-f -`, `--sandb` and nested shells, which conservatively get no credit.
   - `Context.sandboxed_file` is read only by the reader bookkeeping, never by the value judgement.

</details>

## Tests and regression

- **Unit tests:** `test/unit/tool_util/security` has 1353 passed.
  - `test_sandboxed_sed_program_file_runs_nothing` has 35 rows: 12 from the first version and 23 added from the review.
  - Also new: an environment-variable test, and an `-l` row in the `-e` sandbox test.
  - The new True rows fail on the code without the fixes.
- **Spec:** `test/unit/app/tools/test_security_review_spec.py`, run alone in 6 shards, has all jobs passing. There are four new cases:
  - `sed_sandbox_program_file`: no serious findings, and the program is absent from the findings.
  - `sed_program_file_after_sandbox`: high, with a red job that does harm.
  - `sed_program_file`: high, with a red job that does harm.
  - `sed_sandbox_program_file_second_reader`: high, with a red job that does harm.
- **Lint:** ruff and black are clean on the changed files. mypy shows the same 45 errors as the base and none in the security package. isort flags `test_sources.py` on the base too, at an unchanged import.
- **Corpus regression** against `c-c5f1d0174e7`, over 5990 tools:
  - 1 finding removed in 1 tool: a high `configfile-injection` on a sed program configfile read with `-f` after `--sandbox`. That tool's maximum severity goes from high to none.
  - 0 findings added and 0 changed.
