# Review: sample sheet fix, select quoting, and `stock_tools_known_findings`

Normal review subagent, 2026-11-28, of `fba1e4a22f0`, `cfa9ffcbba3` and `fa27544b155` (25.1), their 26.1 copies, and the first version of `stock_tools_known_findings` (`827aa5caf3a`). Nothing blocking and nothing security-sensitive.

**Acted on:**
- The sample sheet test helper now calls `DatasetCollectionPopulator.create_sample_sheet` instead of posting by hand. This is folded into the baseline commit, now `b12912b4fc2` (26.1: `d38f3128975`).
- The catch-all `false_positive` reason is split into `color_value`, `user_object`, `galaxy_written_path` and `collection_output_element`. Each analyser gap can then be dropped from the list on its own.
- The color reason now names `afa302dc95d` (color values checked on every path). That commit is on dev and 25.1 but not on this branch's base, which the debrief notes.
- Tools the review can't fully analyse are pinned in a new `unanalysed:` list: `cheetah_problem_syntax_error` and `cheetah_problem_unbound_var_input`.
- `feature_under_test` now says what each tool tests, including that `command_reads_configfile` reads Galaxy's inputs JSON back.
- The test uses `VULNERABILITY` from the report module, `FUNCTIONAL_TOOLS` moved to `_util.py` and is shared with `test_rules.py`, and the test fails when a reason is undescribed or unused.
- The dev regex commit's message says why the three identifier tools keep `shlex.quote` there.
- Framework tests of the cherry-picked test tools on the dev base were already run: 28 of 28 passed.

**Not acted on:**
- A red case for a column value or name with a trailing newline. It passes only because Galaxy's column check uses `$`, and fixing that check would break the test. The template handles it; the check itself is an open question for John.
- Fixing `has_special_characters` (`$` instead of `\Z`/`fullmatch`). It's Galaxy model code outside this branch's scope.
- Mixed `col_def` / `$cell` style in the template: the first is the tool's existing line.
- Other line separators (`\v`, `\f`, `\x85`): Galaxy's tabular readers split only on `\r` and `\n`.
- Parameter names in the list's keys: line-free (tool, rule, severity) counts stay. A fix that adds a same-rule finding in the same tool would cancel out; that is accepted.
- YAML tools in the scan: they have no findings today, and the review reads only XML templates.
- Enforcing sort order and unknown entry fields.

<details>
<summary>Full review</summary>

**Verdict.** Nothing blocks either branch, and nothing security-sensitive. On `stock_tools_review_clean` the template fix and the select quoting are correct. The new API test helper should reuse the existing populator, and the red/green test covers one of the three surfaces the fix changes. On `stock_tools_known_findings` the design is reviewable and every listed reason spot-checked holds. Split the catch-all `false_positive` reason, and pin templates the review can't analyse.

Part 1 checks: patch-ids of the three commits match the 26.1 alt's. The template is correct (`#import re`, the `##` line emits nothing, `map()` consumed once, empty rows keep `name\t`, header unchanged). Select quoting is correct: `SelectToolParameter.to_param_dict_string` returns `"None"` for None or `[]` and otherwise sanitizes (`'` to `__sq__`); `data_column`, `group_tag` and `genomebuild` are subclasses; every tested value prints as before; quoting also stops globbing of `*` and `?`.

1. should-fix: `_build_sample_sheet` duplicates `DatasetCollectionPopulator.create_sample_sheet`.
2. should-fix: the red/green test covers only element identifiers; add a value ending in `\n` and a header case.
3. should-fix (follow-up): `has_special_characters` uses `re.match(r"^[\w\-_ \?]*$")`, whose `$` matches before a trailing newline; use `fullmatch`.
4. nit: mixed `col_def` / `$cell` style.
5. nit: `[\t\r\n]` misses other `splitlines()` separators; acceptable.

Part 2 checks: the test passes in about 16s; ruff, black, isort and mypy clean. Eight cherry-picks are patch-id identical to the 26.1 alt; the three identifier tools are byte-identical to `22feb23fb4b`; the 26.1 identifier_single re.sub commit correctly drops out. Reasons spot-checked: echo_value (all, by script), model_attributes `$__user__` (a real false positive; the analyser treats `$__user_email__` as sanitized but `$__user__.email` not), collection output elements, Galaxy-written paths, cheetah_problem_unbound_var, discover_long_name and legacy_home_probe.

6. should-fix: the color reason isn't true on this branch's base; `afa302dc95d` is on dev and 25.1 but not in `590a784bd04`.
7. should-fix: split the catch-all `false_positive` reason by analyser gap.
8. should-fix: templates the review can't analyse (`report.unanalyzed`) are invisible; pin them.
9. nit: `command_reads_configfile` reads Galaxy's own (sanitized) inputs JSON; say so.
10. nit: key granularity is a reasonable trade-off; refs could make entries self-documenting.
11. nit: XML-only scope deserves a comment; use `VULNERABILITY`; share `FUNCTIONAL_TOOLS`.
12. nit: unused reasons and unknown fields aren't checked.
13. nit: the dev regex commit message should say the three dev-form identifier tools keep `shlex.quote`.

Not verified by the reviewer: framework and API tests on the dev base (since run: framework 28/28).
</details>
