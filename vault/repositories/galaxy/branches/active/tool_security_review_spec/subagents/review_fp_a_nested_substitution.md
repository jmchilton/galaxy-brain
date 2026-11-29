# Review debrief: FP-A, a command substitution in a nested shell's program text

FP-A is not a false positive. In tool XML, `\$` is Cheetah's escape and renders as `$`. So in the framework test tool's `sh -c "exit \$(cat '$input')"`, the outer shell runs the substitution and writes the dataset's content into sh's program text. The spec analyser's high `nested-interpreter` there is correct. Branch 1 does not report it, so the re-sync should add `exit_code_from_file` to the known-findings list. I made no change to the analyser.

The single commit `ec38217bcc0` on `tool_security_review_spec_fpa` (worktree `~/tool_security/analyser_fpa`, from `ba8027050de`, not pushed) only pins this behaviour:
- **Spec cases:**
  - the Cheetah-escaped form is a red case;
  - the shell-escaped `\\$` form is a green case with no `nested-interpreter` finding;
  - the single-quoted form is a green case, the same.
- **Unit rows:** sh, bash, backticks, a `${x:-...}` default, a shell nested in a shell, eval and python -c.

The reviewer independently confirmed the conclusion and found no blocker in the diff. I acted on all of its nits:
- the "not code" unit test now rules out `nested-interpreter` at any severity;
- one comment now uses Cheetah-level notation;
- the commit message starts with "Baseline tests", because the commit only pins current behaviour.

Not acted on:
- **Pre-existing analyser and job-check gaps.** The reviewer's probes surfaced eight; one is a should-fix in the job check for this case's own shape. None is a regression from this commit, since the commit changes no analyser code, and all are outside FP-A's scope. Details are in the private reports for the coordinator to triage.
- **Unit rows that repeat a spec case** (nit). I kept them; they are cheap.
- **Rewriting the test tool with a shell-level escape.** That belongs to the stock_tools_review_clean branch.

<details>
<summary>Review (non-sensitive)</summary>

The reviewer was a general-purpose subagent (Claude Opus 5.5) working read-only, with probes.

1. **Core claim: confirmed.**
   - Cheetah removes exactly one backslash before `$`. `\$(` becomes `$(`, which is code inside double quotes. `\\$(` becomes `\$(`, which the outer shell passes on as text. `\\\$(` becomes `\\$(`, where the outer shell reads a backslash and still expands, so it is code.
   - Galaxy's command-line building changes no escaping; it only joins lines.
   - Real sh with a harmless payload shows that the tool's form runs content as code. The escaped, single-quoted, `$'...'`, `eval '...'` and escaped-backtick forms do not.
2. **Diff: correct.**
   - The spec cases follow the format of `dataset_content_substitution(_quoted)`.
   - The doc strings render `\$` and `\\$` literally in the generated docs.
   - The nits are listed above.
3. **Soundness.** The diff changes no analyser code, so it cannot make outer-spliced content read as a mere expansion. The quoting forms the brief listed were probed, and the gaps found are pre-existing (private report).
4. **Tests: all pass.**
   - `test_review.py`: 756 passed.
   - `test_security_review_spec.py -k dataset_content_nested_shell`: 136 passed.
   - `test_spec.py`: 208 passed.

</details>
