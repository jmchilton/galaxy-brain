Run via Claude Opus 5.5.

# Test challenges debrief

Scope: the tests that phase 2 of the sweep fixes (t28, `f8955682e6d..f46640ba3b3`, 10 commits) added or changed. The causes are FP-7 (the `$__user__` object), FP-6 (`map(int)`), the namespace strings and `.unsanitized`, FP-18 (`word(` after an argument), FP-22 (echo and printf), FP-21 (literal `#if`), FP-20 (server calls that return None, and server file sinks), and FP-19a, b and c (dict values, `.value` narrowing, and `or`/`and` narrowing). That covers:

- `test/unit/tool_util/security/test_review.py`, `test_sources.py` and `test_spec.py`;
- `test/unit/app/tools/test_security_review.py` and `test_security_review_datasets.py`;
- the spec cases in `spec/cases.yml`, which `test_spec.py` and `test_security_review_spec.py` run.

Phase 1's challenge is in `earlier_drafts/3/`, and I didn't redo it.

## Verdict

The tests are at the right layer. Every new unit row is a black-box row through `review_tool_source`. There are no mocks. The spec cases run real tool XML through real jobs with harm checks.

I ran 132 mutations of the new code paths, 4 to 29 per cause:

- Against the tests as they stood (after the drops below), 76 turned a test red at an assertion and 56 survived.
- 26 of the survivors were real gaps. I added a row or a test for each. Each new row fails under its mutation and passes at the head.
- The other 30 survivors are masked by another reading, can't be observed, are unreachable, or would only over-report (details below).

I dropped 7 unit rows that repeat a spec case: the same template shape, the same param reading, and the same rule and severity.

No mutation showed a bug in the new code. While probing one survivor I found an older under-read that phase 1 had too, so it isn't from phase 2. It is reported to John separately.

## Commits

On top of `f46640ba3b3`, not pushed:

| commit | what |
|---|---|
| `ca745b53866` | Drop the unit rows a spec case pins from the tests of the phase 2 sweep fixes (7 rows) |
| `f21d695968b` | Pin what mutations of the phase 2 sweep fixes left untested in their tests (25 rows, 5 of them in a new test, and 1 plain test, for 26 gaps) |

Only `test_review.py` and `test_sources.py` changed. No analyser code changed, so no regression corpus run was needed. The held refs are untouched.

## Rows dropped as duplicates of a spec case

| cause | dropped row | spec case that pins it |
|---|---|---|
| FP-22 | `echo '$text'`: no option | `echo_and_printf_arguments_are_not_options` |
| FP-22 | `printf '%s' '$text'`: no option | `echo_and_printf_arguments_are_not_options` |
| FP-22 | `printf '$text'`: low option-injection | `printf_format_option` |
| FP-21 | `#if '$text' == 'x'`: the body never renders | `literal_comparison_branch_is_dead` |
| FP-21 | `#if '$text' != 'x'`: the body always renders | `literal_inequality_branch_always_renders` |
| FP-20 | `#silent os.makedirs('d_' + str($text), ...)`: high server-injection | `server_file_call_silent` |
| FP-19b | `#if str($text) in ['fast', 'slow']` then `${text.value}`: none | `plain_literal_narrows_raw_value` |

The rows that pin a variant or a limit the spec doesn't have stay, for example `/bin/echo`, `command echo`, `printf -v`, echo in backticks or `<(...)`, `tool "$(echo ...)"`, and the `X` and `__` literals. The mutations ran against the tests after the drops. V10 (FP-19b) is red only through `plain_literal_narrows_raw_value`'s review check, which confirms that the drop loses nothing.

## Mutation results

The static mutations ran with the unit suite: `test/unit/tool_util/security` and the two `test/unit/app/tools` files. These include `test_spec.py`'s review check of every case. For each survivor, I also ran the spec jobs of that cause's cases before judging it. The FP-7 job-check mutations (UJ1 to UJ5) are red only in those jobs.

| cause | red / run | survivors that were real gaps, now pinned | survivors left |
|---|---|---|---|
| FP-7 (user object) | 13/29 | U2, U3, U5, U6, U11, U13, UI2, UI4 | U4, U10, U15, U17: masked. U19, U20: unreachable. UI1: no effect. U14: still sound |
| FP-6 (`map(int)`) | 4/4 | | |
| namespace strings, `.unsanitized` | 5/8 | N1, N2 | N4: unobservable |
| FP-18 (`word(`) | 5/16 | S3, S7, S10, S12, S15 | S4, S5: conservative fallbacks. S6: over-report. S13, S14, S16: masked |
| FP-22 (echo, printf) | 6/9 | E5 | E4, E7: masked |
| FP-21 (literal `#if`) | 8/12 | L2, L5, L9, L10 | |
| FP-20 (None calls, file sinks) | 11/14 | F11 | F6: over-report. F13: message text only |
| FP-19a (dict values) | 12/17 | | D2, D3, D8: masked. D13: over-report. D17: masked by an older gap |
| FP-19b (`.value` narrowing) | 6/13 | V5 | V4, V6, V13: masked. V9: unobservable. V7, V12: over-report |
| FP-19c (`or`/`and`) | 6/10 | O4, O6, O7, O8 | |

What each pinned gap was:

- **FP-7**:
  - U2: `.unsanitized` of what the sanitized user object reaches (`$__user__.addresses[0].unsanitized.desc`) was untested. The mutation reads it as sanitized, so there was no high finding.
  - U5, UI4: what a method of the user object gives (`all_roles()[0].unsanitized.name`). Dropping `SanitizedObject.called()`, or the use of `called()` in a call of an opaque object, loses the object and its `.unsanitized`.
  - U3, U6: a list of the user object that the template adds to in place (`$a.append($free)`, then `$a[-1]`) reads back what was added. The mutations kept reading it as sanitized.
  - U11, U13: a preference read through `items()` or `.copy()[name]` is traced and checkable. The mutations made it untraced, so every job would be refused.
  - UI2: `#del $l[0]` reorders a local list. Without `_unorder`, the old position of each item is kept, and `l[0]` reads as `'safe'`.
- **Namespace strings**: N1, N2: `.unsanitized` of a job parameter (`${unknown.unsanitized}`). The spec case's tool also writes `${__galaxy_url__.unsanitized}`, which masked the job-parameter path.
- **FP-18**: the exceptions of `after_argument` that bash's grammar gives were untested, except `@(`, `coproc` and `case`. Now each one is pinned:
  - S3: `declare -a a=(...)`;
  - S7: `function int(...)` followed by a call of `int`;
  - S10: a `[[ =~ ]]` regex;
  - S15: the extglob characters other than `@` (`!(`).
  - S12: a newline is a separator. It is pinned by a param whose value can hold a newline but none of `;&|`.
- **FP-22**: E5: nothing tested the reset of `formatted` at a new command. Without it, `printf '%s' a; printf '$text'` reads the second format as text.
- **FP-21**:
  - L2: `not` of an always-false comparison;
  - L5, L9: `not in` and `!=` that are always false (`'$text' != '$text'`);
  - L10: a chain whose second comparison fails (`'a' < 'b' < 'a'`).

  Without these rows, unfolding the test only added findings, so it passed.
- **FP-20**: F11: a local set to what a None function returns (`#set $r = os.makedirs($text)`, then `tool $r`). The mutation drops the CLEAN result, so `$r` carries `$text` into the command.
- **FP-19b**: V5: `all` rather than `any` over the nodes of the compared value. With `$x = $text if $count else $letters`, the letters side can't narrow `.value`.
- **FP-19c**:
  - O6: a side tested through `str()`;
  - O7: a side whose narrowing is a pattern (`re.match`), as the first side or the last;
  - O4, O8: a side whose narrowings apply in turn (`(re.match(...) and $free == 'a') or ...`).

The survivors I left:

- **U4, U15** (`element()` of the sanitized object and of the preferences through `super()`): masked, because the fallback carries the same characters and source. **U10** (the early `changed` return): masked, because `preference()` and `_any()` check `changed` themselves. **U17** (`get()` of a computed name through `stringify(receiver)`): masked, because the receiver's text is the same sanitized preference.
- **U19, U20** (the `changed` branch of `_any()`, and `changed` passed to a copy): unreachable. Once `changed` is set, `attr()` returns before `get`, `items` or `copy` can reach them. `element()` checks `changed` first.
- **UI1** (`attribute(..., "__delitem__")` on `#del`): no node reacts to `__delitem__`, so it has no effect.
- **U14** (other dict methods of the preferences, such as `pop`, read as any preference instead of untraced): the job check reads every preference for that ref, so the reading stays sound.
- **N4** (`.unsanitized` of an account string with the sanitizer off read as untraced): with `sanitize="false"` the value is a plain string, and `.unsanitized` fails the template.
- **S4, S5** (a dynamic word, or one past the word limit, before `(`): the lexer doesn't know how such a word ends, so it doesn't lower the finding. The branch only lowers it for values without a separator, which can't run a command there either way. **S6** (an assignment word before `(` read as a command): over-report only. **S13** (`&` and `|` out of `SEPARATORS`): masked, because a value with them starts a command on its own. **S14, S16** (frame kind, `first_arg`): masked.
- **E4** (any option ends printf's options): masked, because bash's printf has only `-v` and `--`. **E7** (option reading after the format): masked, because the written position already rules out an option.
- **F6** (`os.write` counted as changing the server): over-report only. **F13**: changes only the finding's wording.
- **D2** (`not base.nodes`): masked, because a join with nodes has no known values. **D3, D8** (`{**d}` and `dict(**e)` read as known values): masked, because the merged dict carries its own content into the values. **D13** (a clean scalar side giving no known values): over-report only. **D17** (the `tainted` check of `_subscripted`): masked by the older under-read reported separately.
- **V4** (`not found.tainted`) and **V13** (`exact=True`): masked. **V6** (any ptype): besides text and hidden, only file params and unknown types reach this line, and I found no template where it changes a finding. **V9** (`wrapped`): unobservable, because a value without a wrapper has no `.value`. **V7** (tool-level `sanitize="false"`) and **V12** (hidden params): over-report only.

### The "red before its fix" claim

I spot-checked it with the mutations that revert a fix's main condition, 1 to 3 per cause: M1, M2, U1, U8, UJ2, UJ3, N3, N5, S1, S11, E1, E6, L1, L8, F1, F10, D1, D9, V1, V11, O1 and O2. Each one turned that cause's new rows red at an assertion, not at an import or a fixture (UJ2 and UJ3 in the spec jobs). The claim holds. The rows I added are regression guards for phase 2's readings. They fail under their mutation, which is what they are meant to do.

## Other challenges

- **Changed older rows.** Phase 2 changed several older rows from `echo` to `tool`: in `test_sources.py`, `MAYBE_UNSET`, and a lambda row. It also moved `test_absent_findings` to a tool whose only finding is still a low option-injection. FP-22 reads echo's arguments as text, so these rows needed a command that reads options. The change keeps what they test. I kept them.
- **The `USER_PREFERENCE` app test** now turns the sanitizer off. That is where a preference is still a checkable raw value. I kept it.
- **E2E or API tests.** There is no UI, and the spec jobs already run the real evaluators, so none are needed.
- **Lint.** ruff and black are clean on both changed files. isort reports the `RAW` import order in `test_sources.py`, which is the same at `f46640ba3b3`.

## Checks

At the head (`f21d695968b`):

- `test/unit/tool_util/security`: 1303 passed.
- `test_security_review.py` and `test_security_review_datasets.py`: 133 passed.
- `test_security_review_spec.py -n 3`, run alone: 5296 passed in 10 minutes.

At `ca745b53866`, the unit suite passes: 1410 tests across the three paths.
