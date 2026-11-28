# Review 2: known gaps, named-shape claims and the definition (normal review)

**Scope.** The commits after the coordinator added John's definition of "unsure": `e19ce2db751`, `5674b99fa8c` and `c62e4616c99`.

**What I acted on.** I acted on all three must-fix items and most should-fix items, in `e7ec3e56ae3`.

Must-fix:
1. **The definition contradicted the gaps text.** The definition read as if gaps already come out unsure. It now says the known gaps are silent today and pinned until the review gives what it should. The gaps intro says the silent gaps (all but `mutator_passed_on`, which gets the strict check per job) are read as clean by both designs.
2. **The definition spoke of user values only, and two pipe gaps had none.**
   - The definition now also covers each place a tool does what a capability rule names.
   - `gap_process_substitution` writes a user value into the text the shell runs.
   - A new gap, `gap_here_string` (`sh <<< "echo '$word'"`), covers here-strings and here-documents.
3. **`gap_pipe_to_interpreter` was outside `capability-pipe-to-shell`'s scope.** It is now a `nested-interpreter` gap, with a user value in the text piped into `python`.

Should-fix:
- **Weak shape check.** A named shape now counts only as a whole word (`_shows`), so `sed` no longer matches "closed" and `ln` no longer matches "line".
- **A known-gap guard in `unsure_problems`.** A known gap of a rule can't be an example, and no known gap can be followed template code.
- **`expect` was free text.** It defaults to the rule, and must be a rule or start with `uncheckable-`. Tests cover both closing paths and the validation.
- **Silence wasn't pinned.** Every gap case pins `serious_rules: []` and `codes: []`.
- **`.history`.** It is added to the model gap.
- **Definition against intro.** Unsure is reported as an unchecked location, a code or both, and the missing `uncheckable-not-analysed` is named.

Nits, acted on:
- The findings page groups shapes by case.
- The report's "every branch reads the gaps as clean" is now limited to the silent gaps.
- The `-c`/`-e` outside-claims item says what is and isn't claimed.
- `chmod u+s` is a new known gap (`gap_setuid`, `capability-privilege`), not an outside-claims item.

**What I did not act on, and why:**
- **Requiring a shape to appear in a finding's message.** Messages do not name every shape: `bash -c` reads as "sh program text", and a `<code>` file as "Loads the Python file". The `variable-name` shapes are example values, which only the case doc names. A whole-word match on the tool and the doc, plus the rule's finding, is the check. A case with two shapes (`ln` and `mv`) reports both by name, as the reviewer saw.
- **The uncheckable codes' named shapes.** This is a follow-up, already in the consistency report.

<details>
<summary>Full review</summary>

The reviewer confirmed that `known_gap` closes on the rule or the expected code, that `rule: None` is sound, and that known-gap cases are barred as findings-page examples and claim cases. 181 tests passed.

Must-fix:
1. The definition said "never as clean", while the gaps intro said both designs "treat it as clean". This is wrong for `mutator_passed_on`.
2. "Each place a user value reaches": the pipe and capability gaps had no user value. The reviewer probed user-value variants, all silent apart from a low `option-injection`, including a here-string. The definition needs capability wording.
3. `gap_pipe_to_interpreter` is outside its stated rule's scope by its own `why`.

Should-fix:
4. The `_claim_problems` substring test is weak (`sed` against "closed", `ln` against "line", `&`). Search the tool only, use word boundaries, or require the finding's message.
5. No known-gap guard in `unsure_problems`.
6. `known_gap.expect` is a free string. Validate it, or default it to the rule.
7. Pin `serious_rules: []` and `codes: []` on the gap cases.
8. `.history` is silent like `.dataset`.
9. The definition said unsure comes with a code, while the intro had a codeless strength.

Nits:
10. Findings-page shape line noise.
11. The report's wording for `mutator_passed_on`.
12. The `-c`/`-e` outside-claims wording. `chmod u+s` is silent, so call it a gap or outside the claims.
13. No semicolons in prose.

Probed and found flagged or clean (no gap):
- shell pipes: `bash -s`, `/bin/sh`, `env bash`, `zsh`, `xargs sh -c`;
- `/proc/self/environ`;
- `awk '$word'`, `sed w`, `cp -t`, `curl`;
- template `os.system`, `importlib`, an aliased `open`, `os.listdir`, `os.getcwd`, `os.getpid`, `os.remove`, `pathlib`, `socket`.
</details>
