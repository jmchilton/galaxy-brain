# Review debrief: sweep fixes phase 2 (t28), batch 3 (account and request strings, FP-18, FP-13)

I acted on review findings 1–4 and folded each fix into its cause commit. A focused re-review confirmed the fixes. After them the range is `e4da83767c8..0af45631b76`, which is pushed as a checkpoint. FP-13 was skipped before review because it needs a design decision, and the review agreed.

Not acted on:
- **FP-13 is a design question for John.** The cause is not the shell receiver tracking the catalogue names. It is path-insensitive merging of correlated conditions:
  - in a `#for` loop whose body ends in `| tee` followed by a conditional `&&`, the state of the iteration without the `&&` flows into the next iteration;
  - two sibling `#if`s with the same condition merge the same way.
  - A fresh receiver at the join would clear a true positive when the condition is loop-invariant, so the cheap fix is unsound.
  - A correct fix must relate loop-index conditions to the sequence length (`$i < len(seq) - 1`, also through a `#set` local). Peeling the first iteration covers only the leading `#if $i > 0` idiom, which the corpus does not use.
  - Options: a narrow recognised idiom, or accept it as a known over-report.
- **Catalogue item E is widened, still open.** A string method, slice, index or iteration item of an account or request string (and of `$__user__.email`) reads clean or sanitized through a later `.unsanitized`. Galaxy renders the stored value raw. The suggested fix: the element of a `wrapped=False` value is another such value. Do it together with the method form.
- **Catalogue item I (new, pre-existing FN):** `coproc` is not a lexer keyword, and a case pattern's `)` does not start a new command. So `coproc $p`, `coproc x { $p; }` and `case a in a) $p;; esac` read as medium arguments, not command position. FP-18 now excludes both contexts.
- **Catalogue item J (question, unverified):** `chromInfo` can carry a sanitized dbkey that holds a space, `*` or `?`, but it is modelled as clean.
- **Harness nit, not done:** FP-18's syntax-error greens can't carry `harm: true`, because the harness requires return code 0 for harm greens. A harm green could declare the failing return code it expects. Until then, nothing tests the claim that bash runs nothing on these lines. It is pinned by bash probes in the review only.

<details>
<summary>Review (non-sensitive)</summary>

The reviewer was a general-purpose subagent (Claude Opus 5.5), read-only and allowed to probe. It reviewed `e4da83767c8..857e24302a6`, then re-reviewed the fixes (`..0af45631b76`).

1. **should-fix, FP-18:** `coproc NAME($p)` was cleared, but bash runs a coprocess with a subshell body there (probe: the marker was created). Done: no call reading after `coproc`, with a unit row.
2. **should-fix, FP-18:** a word in a case arm was read as an argument of `case`, so `int($p); int` in an arm was cleared. Done: no call reading in a case arm, with a unit row. The commit message now lists every context where the command reading stays.
3. **should-fix, sibling path of the account strings:** the values a request parameter can replace (`__galaxy_url__` and others), in a tool that keeps its job parameters, and undeclared job parameters still read clean through `.unsanitized`. Done: they are built like the account strings, and a job parameter's `.unsanitized` is raw and untraced. Spec cases `request_parameters_unsanitized` and `request_parameters_sanitized` cover it.
4. **nit:** `$__user__.email` and `.username` now share the account strings' definition. Done.
5. **nit:** a harm green that expects a failing return code. Recorded above.
6. **note:** FP-18's reds are neighbour reds and can't fail at the parent of an FP fix. Its greens and unit row pin it, and they fail at the parent.
7. **note:** item E now also covers the account strings.

**Re-review:**
- coproc and case arms are back to command-position high.
- `.unsanitized` is raw and untraced through getVar, `#set`, `#def` and `.unsanitized.lower()`.
- With sanitize off, every form is traced to the right key, and every new key resolves in the job's param dict. There is no unresolvable job-check source, the batch 1 class of bug.
- Every new red fails at the parent.
- The re-review found one new nit, slices and items: it is folded into item E above.

**Also checked and fine:**
- Galaxy's rendering of the four account values (`$__user_email__`, `$userEmail`, `$__user_name__`, `$dbkey`), confirmed with the reviewer's own render test.
- The shapes FP-18 keeps high: after `then`, `do`, `{`, `!`, `time`, `|&`, `function`, wrappers and assignment prefixes; inside backticks and `<(`; after a heredoc; built by `#if`; extglob `?( *( +( @( !(`.
- The shapes it downgrades are bash syntax errors.
- The regression diffs match.

</details>

## Commits and regression (per commit, against the previous run)

| commit | cause | removed | added | changed | tool events |
|---|---|---|---|---|---|
| `5b69def365a` | FN: `.unsanitized` and string methods of the account strings and request parameters | 0 | 0 | 0 | 0 |
| `0af45631b76` | FP-18 | 2 high (command-position) in 1 tool | 0 | 2 (context text only) | 0 |

FP-18 matches the catalogue's reach. The tool keeps its other findings. No corpus tool reads `.unsanitized` of these strings.

At `0af45631b76` these pass, and lint is clean:
- 1163 security unit tests;
- 133 tests in `test_security_review.py` and `test_security_review_datasets.py`;
- 4716 spec job tests, run alone.
