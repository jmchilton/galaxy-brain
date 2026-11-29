# Review debrief: sweep fixes phase 2 (t28), batch 4 (FP-19, FP-20, FP-21, FP-22)

I acted on every review finding except two pre-existing gaps, which are now catalogue items. I folded each fix into its cause commit, and two focused re-reviews confirmed them. After the fixes, the range is `0af45631b76..f46640ba3b3`, which is pushed as a checkpoint. FP-19 became three commits:
- (a) dict keys and values;
- (b) narrowing the raw value of a text param;
- (c) `or` and `and` narrowing. This one goes beyond the catalogue. The membership evidence tool tests `$x == 'a' or $x == 'b'` on a `#set` local. The review judged it sound and worth keeping.

Not acted on:
- **Catalogue item K (new, pre-existing FN).** A raw string joined with a dict, for example `{'a': 'x'} if $c else json.loads($free)`, loses its taint when subscripted. Here `join` takes the element of each side strictly. FP-19a does not make it worse.
- **Catalogue item L (new, pre-existing FN).** Values echoed into a shell, such as `echo '$p' | sh`, are not modelled as a script. A nested shell's output in a command substitution (`$(sh -c "echo '$p'")`, `$(eval ...)`) is not tracked either.
- **Known gaps of FP-22, named in its commit message:**
  - echo's output piped to a program that takes arguments (`echo '$p' | xargs rm`). The pipe comes after the word is read, so catching it needs a deferred verdict.
  - Wrapper options that take a value (`exec -a echo`, `env -u echo`) can make `echo` look like the receiver.
- **Known gap of FP-20:** `pathlib` file methods (`Path($p).unlink()`). The review has no per-function model for them, only the module import. It is named in the commit message.
- **Pre-existing, noted by the implementer:**
  - `printf -v '$p'` sets any shell variable, and an array subscript there can run a command. It gets no finding, and `read`, `mapfile` and `getopts` are likely the same.
  - `builtin echo` keeps an over-report.
  - FP-21 does not fold bare literal tests (`#if 0`) or `and`/`or` of literals.
- **Environment:** /tmp is a per-user-quota tmpfs, and it filled during this batch, mostly with leaked `/tmp/tmp*` dirs from many sessions' spec runs. The batch's later runs used `TMPDIR` and `--basetemp` under `~/tool_security/`. Someone should clean /tmp.

<details>
<summary>Reviews (non-sensitive)</summary>

The reviewer was a general-purpose subagent (Claude Opus 5.5), read-only, with probes. It reviewed `0af45631b76..03a451130da`, then re-reviewed the fixes twice.

**Review 4:**
1. **should-fix, FP-22.** Inside a command substitution, backticks or a subshell, echo's output becomes another command's arguments. Skipping option-injection there dropped the only finding for `rm "$(echo '$p')"`.
   - Done: echo and printf skip it only in a top-level command.
   - New spec case `echoed_operand_option`. The pipe shape is documented as a known gap.
2. **should-fix, FP-20.** The table of functions that return None held the server file-changing `os` and `shutil` functions. Reading their placeholder as writing nothing removed the only finding that refused the job, so a user value could name the server path they change.
   - Done: a user value in their arguments is a high server-injection, in both the placeholder form and the `#silent` form.
   - The `#silent` form was already unguarded at the parent.
   - New spec cases `server_file_call_named_by_value` and `server_file_call_silent`.
3. **nit:** printf's "has its format" state gets its own frame field. Done.
4. **nit:** wrapper option arguments. Named in the commit message.
5. **question:** `and`'s false side should narrow like `or`'s true side, by De Morgan. Done, with unit rows.
6. **pre-existing:** item K.

**Review 4b:**
- Findings 1, 2 and 5 are closed. Argument positions, keywords and aliases of the server file functions are all caught, and `and` narrowing is sound with mixed targets.
- **should-fix:** the new file-sink list was a partial copy of the capability review's `os` write list, and the two already disagreed (`os.replace`, `shutil.move`, `shutil.copy`, ...). Done: one shared `OS_WRITE` table, plus the shutil functions that write.

**Checked and fine:**
- **FP-22's removals:** all 137 are echo, or printf after a literal format. The kept printf findings sit at the format position. The options of echo in bash, dash, zsh and busybox only change what is written.
- **FP-21:** every "literal" form Cheetah compiles to a string constant in a directive (`'$p'`, `"${p}"`, triple-quoted, `u''`/`b''`, `#compiler-settings`, `#def` arguments, `#raw`) was confirmed with Cheetah. Names, specials, locals and loop variables are never folded.
- **FP-20:** every entry in the None table returns None, and matching is by resolved name, so a shadowing `#set` or `#def` keeps its reading. Cheetah writes no text for None.
- **FP-19a:**
  - Every in-place change keeps the value reported: `update`, `setdefault`, `+=`, `|=`, `dict(d, k=...)`, `{**d}`.
  - Item F is no worse.
  - The job check reads the right source.
- **FP-19b:**
  - Galaxy's sanitizer maps character by character, with no trimming or case folding. So a sanitized text with no `X` and no `__` equals its input, and narrowing `.value` to such a literal is sound.
  - It is not applied with custom sanitizers or to other param types.
- **FP-19c:** short-circuiting is sound, and only targets that every side narrows are narrowed.
- **Spec cases:** every new payload green and guard red fails at its parent, and the conventions hold.

</details>

## Commits and regression (per commit, against the previous run)

| commit | cause | removed | added | changed | tool events |
|---|---|---|---|---|---|
| `e5327069065` | FP-22 echo/printf | 137 low option-injection in 102 tools | 0 | 1 | 54 |
| `ce5f3b02382` | FP-21 literal `#if` | 0 | 0 | 0 | 0 |
| `727c6687567` | FP-20 server call returning None | 2 high in 1 tool | 0 | 0 | 0 |
| `b050d66457d` | FP-19a dict values | 3 (2 high, 1 low) in 2 tools | 0 | 0 | 1 |
| `c2e889e4d6b` | FP-19b `.value` narrowing | 0 | 0 | 0 | 0 |
| `f46640ba3b3` | FP-19c `or`/`and` narrowing | 3 (high, medium, low) in 2 tools | 0 | 0 | 1 |

The catalogue's FP-22 reach (60 findings in 46 tools) came from an older baseline match.

At `f46640ba3b3`:
- 1284 security unit tests pass;
- 133 tests in `test_security_review.py` and `test_security_review_datasets.py` pass;
- 5296 spec job tests pass, run alone.

Lint is clean, and mypy matches the parent.
