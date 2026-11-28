# Review: sanitizers on discover_long_name and legacy_home_probe

**Top line:** The change is correct and I found nothing to fix. Both sanitizers work as intended, the values the tests pass come through unchanged, and no `/`, `~` or other path separator survives. Each commit passes the known-findings unit test on its own. The review's path-traversal findings on both tools disappear. The 26.1 alt's XML diff is identical to the dev one. One residual edge exists (`probe_name` of `.` or `..`); it only touches a directory's mtime and I don't think it needs action.

Commits reviewed: `20895ef700d` and `8bd40daccda` (dev-based `stock_tools_known_findings`), and `861d02eea4a` (26.1 alt). No security issues found, so no private report was written.

## Findings

1. No change needed (low): `legacy_home_probe` still accepts `.` and `..` as a whole name, so `touch "$HOME/.."` is possible.
   - `touch` on an existing directory only updates its mtime, and only if the job user could already do so. No file is created or written.
   - If you want it closed, add a `<validator type="regex">^[A-Za-z0-9_-][A-Za-z0-9_.-]*$</validator>` to the param. I would not, because it adds a validator for a theoretical mtime touch in a test tool.
2. No change needed (info): `discover_long_name` accepts `.` and `..` too, but the command appends `.txt`, so the result is `..txt` or `...txt`, an ordinary file in the job directory.
3. No change needed (info): the XML comments are accurate. The two commit messages are accurate (details below).
4. Optional (info): the sanitizer block is duplicated across two files. Galaxy tool XML has no shared sanitizer macro for a one-off, and two copies in test tools is fine.

## Not acted on

- Validators or `<options sanitize>` changes: unnecessary, see finding 1.
- Unit tests for the sanitizer: the known-findings test already pins that the review no longer flags these tools.

<details>
<summary>Full review</summary>

### 1. Sanitizer syntax

`ToolParameterSanitizer.from_element` (`lib/galaxy/tool_util/parser/sanitize.py`) reads `<valid initial="...">`.

- `initial="string.ascii_letters,string.digits"` is split on commas. Each item resolves through `getattr(string, ...)`, so you get 52 + 10 characters.
- Each `<add value="_"/>`, `<add value="-"/>` and `<add value="."/>` appends one character. The valid set is 65 characters with no duplicates.
- No `<mapping>` element is present, so `_mapped_chars` is `{}`. Every character outside the valid set becomes `invalid_char="_"` and nothing expands to a longer sequence.
- The sanitizer is used by `ToolParameter.to_param_dict_string` (`lib/galaxy/tools/parameters/basic.py`). That path is skipped only if the tool sets `<options sanitize="false">`, and neither tool does.

I built the sanitizer from each XML file with `parse_xml` plus `from_element`. The two files behave identically. Results:

| Input | Output |
|---|---|
| `../x` | `.._x` |
| `a/b` | `a_b` |
| `~x` | `_x` |
| `normal_name` | `normal_name` |
| `'a'*240` | unchanged (240 a's) |
| `galaxy_home_probe_<32 hex>` | unchanged |
| `.` / `..` / `...txt` | unchanged |
| empty | empty |
| `é`, fullwidth `ａ`, Arabic-Indic digit, `ǅ` | `_` |
| `∕` (U+2215), `／` (U+FF0F), `․` (U+2024) | `_` |
| NUL, newline, space, backslash, `;`, `$(id)`, backtick, `'` | `_` each |
| `-rf` | unchanged |

Unicode lookalikes for `/` and `.` are replaced. They are not in `string.ascii_letters` or `string.digits`, and Python's `in` on the list is exact.

### 2. Values the tests pass

- `test_long_output_name_fails_gracefully` passes `normal_name` and 240 a's. Both are unchanged. The file name is 244 characters with the `.txt` suffix, which is the same as before, so the 255-character message path is unaffected.
- `host_home_probe` yields `galaxy_home_probe_<uuid4().hex>`. That is letters, `_` and hex digits, and it is unchanged. The container test cleans up on the host path it computes from the same name.
- A grep for both tool ids found no other tests or workflows that use them. They appear only in `sample_tool_conf.xml`, the two tests above, and a `MANIFEST.in` line.

### 3. Remaining exits

- `/`, `~`, backslash and NUL are all replaced, so no path separator remains. A name cannot contain `..` followed by a separator.
- `.` or `..` as a whole name:
  - `discover_long_name`: appended `.txt`, so a normal file.
  - `legacy_home_probe`: `touch "$HOME/."` or `touch "$HOME/.."` only updates the mtime of an existing directory (the first is `$HOME` itself).
- Empty value:
  - `discover_long_name`: writes `.txt`, a hidden file in the job directory.
  - `legacy_home_probe`: `touch "$HOME/"` touches `$HOME` and does not fail. This matches the pre-change behaviour.
- Leading `-` is harmless: the argument always starts with `$HOME/` or sits inside a redirection target.
- Shell metacharacters (quotes, `$`, backtick, `;`, newline) are removed. The sanitizer therefore also covers the quoting contexts the tools use (`'...'` and `"..."`).
- `invalid_char="_"` creates no surprising names. Collisions are possible (`a/b` and `a_b` both become `a_b`), which doesn't matter here because the tests pick the names. It replaces the default `X`, which would have been the same kind of substitution.

### 4. Review and unit test

`PYTHONPATH=lib .venv/bin/python -m galaxy.tool_util.security` on both files:

- at `bb67a7136b0` (before): a MEDIUM `path-traversal` on each tool, with "Characters that get through: /", plus the INFO `capability-container` on `legacy_home_probe`.
- at `8bd40daccda` (after): no findings on `discover_long_name`, and only the INFO container note on `legacy_home_probe`. INFO findings are not counted by the known-findings test.

`test/unit/tool_util/security/test_framework_tools_known_findings.py`, run in a scratch worktree at `~/tool_security/review_sanitizers_wt` (removed afterwards; `git worktree list` no longer shows it):

- at `20895ef700d`: 1 passed
- at `8bd40daccda`: 1 passed

The test requires every reason in the YAML to be used by some entry, so removing `file_named_by_test` in the second commit is required. At `20895ef700d` that reason is still used by the `legacy_home_probe` entry, so the first commit is correct alone.

### 5. Commit messages

- `20895ef700d`: accurate. It states the default sanitizer keeps `/` (it does: `VALID_PRESET["default"]` includes `/`), that the allowed set is letters, digits, `_`, `-`, `.`, and that the test names are unchanged. It drops exactly one YAML entry.
- `8bd40daccda`: accurate. It drops one entry and the `file_named_by_test` reason. "No `/` or `~`" is true; `~` is not in the valid set, though `~` is not special inside the double-quoted `"$HOME/$probe_name"` anyway. "any path the job user can write" is a fair description of the old behaviour.

### 6. 26.1 alt (`861d02eea4a`)

- It changes only `test/functional/tools/discover_long_name.xml`, 10 insertions and 1 deletion.
- The diff against its parent is byte-identical to the dev commit's diff for that file. The blob before the change (`18b780d8bec`) is the same on both branches.
- The alt has no `test/unit/tool_util/security` directory, so it correctly has no YAML change.
- Its commit message is the dev one minus the YAML sentence, which is accurate for that branch.

</details>
