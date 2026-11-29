# Review: review_finding tool patch files

**Acted on (implementer, 2026-11-29):** items 1, 5 and 8, plus the UI wording from item 2. They went into tooling commit `dbf35e634ba`, "Show fixed_in: none as no fixed version known", which is its own commit:
- The chain summary skips `fixed_in: none`, and a new test, `test_summary_lists_known_fixed_versions_only`, fails without the fix.
- The admin file view says "no fixed version known".
- The `review_finding` note now reads "an advisory for review findings of the collection" and no longer claims there is no upstream fix.
- The service test's advisory constant is renamed `REVIEW_FINDING_ADVISORY` and given a `review_finding` code.

**Not acted on:**
- **Item 2 (refuse `review_finding` next to an upstream entry).** I kept Galaxy permissive, like `collection_fix` stacked on an upstream entry. Refusing at runtime drops the file's security ops too, and the database's lint already refuses the shape. This is left as a question for John.
- **Item 3 (`authoring: hand`).** Not required. Galaxy uses `authoring` only to vouch for collection-authored ops, and an advisory-only file has none. Also left as a question for John.
- **Item 4 (`outstanding_advisories` and `_log_state` ignore an advisory on an applied unit).** This predates the change and also affects upstream `partial_fix`, so it should be tracked separately.
- **Item 6 (error wording).** Optional, and acting on it would mean another re-pick across all three branches.
- **Item 7 (database docs).** These are t29's files, which I must not touch. The item was passed to the coordinator.

The change is small, correct and well tested. The validation rule does what John approved: `review_finding` exempts only a security advisory from the upstream rule, and a collection fix that leaves review findings sets both flags. The branch 4 cherry-picks match the branch 2 commits hunk for hunk. The tooling rebase changed only those two files. The `schema.ts` hand edit matches what the generator would write. Branch 4's refusal code needs no change. I found no blockers. The main should-fix is downstream: these advisories bring the `fixed_in: none` sentinel, and the tooling renders it literally ("fixed in none"). The other open item is how strict Galaxy should be. It accepts a `review_finding` flag stacked on a security upstream entry, and a flag without `authoring: hand`, and the database's lint rejects both. The `outstanding_advisories` gap on applied units existed before this change; it should get its own follow-up.

## Items for the implementer

1. **should-fix**: `fixed_in: "none"` is rendered as a version. In the tooling worktree, `lib/galaxy/tool_util/security/chain/engine.py:347-354` collects every advisory's `fixed_in` into `summary.advisory_fixed_in`. `lib/galaxy/tool_util/security/render.py:186-187` then prints "advisories say fixed in none". `client/src/components/admin/ToolSecurity/ToolPatches.vue:206-207` shows "(fixed in none, info)". Before this change no loadable file had `fixed_in: none`; the database allows it only on review-finding advisories. Suggestion: skip `"none"` when collecting `advisory_fixed_in`, and in the file view say "no fixed version known" instead of "fixed in none". Add one assertion to the existing chain test and the ToolPatches test.
2. **question (lean: reject)**: `review_finding` stacked on a security upstream entry is accepted at `lib/galaxy/tool_util/patches/model.py:381-387`, and the `stacked_on_upstream` case of `test_review_finding_replaces_upstream_for_security_advisories` pins this. The database's lint refuses such a file ("review_finding is only for a file with no security upstream entry"), and the commit message describes the flag as "in place of a security upstream entry". The admin view would then read "an advisory for review findings with no upstream fix" above a listed upstream PR (`ToolPatches.vue:192-194`). No valid file has this shape, so REVIEW_FOCUS's "prefer rejecting never-working input" argues for refusing it. The case for permissiveness: refusing a file at runtime drops its security ops too. That cost only applies to a file the database's own lint would already refuse. If you keep it permissive, change the UI wording so it does not say "no upstream fix".
3. **nit / question**: The sibling rules diverge. Galaxy requires `authoring: hand` for `collection_fix` (`model.py:377-378`) but not for `review_finding`; the database requires it for both. Either mirror the `collection_fix` rule (`"review_finding needs authoring: hand"`) or leave both permissive. Whichever you pick, say why in the commit message. Galaxy cannot check the database's other `review_finding` rule (the advisory's code must be a `review_*` code), and should not try.
4. **question, out of scope (track separately)**: `outstanding_advisories` (`lib/galaxy/tool_util/security/assessment.py:341-356`, tooling, from 859a8d1f163) ignores a vulnerable advisory on an APPLIED unit. `test/unit/tool_util/security/test_assessment.py:179` pins this ("Applied, the patch fixed what its advisory describes"). The database documents the opposite: in a file with ops, `vulnerable` describes the content after the ops, and the advisory is shown unless the ops are `already_applied`. This predates the change. For `review_finding_residual`, the post-patch static review still reports the findings, so the tool is still listed through its findings. For an upstream `partial_fix`, the hole may be one the review cannot see, and the tool is listed neither way. The startup log has a similar gap: `_log_state` (`lib/galaxy/tool_util/patches/database.py:410`) logs an APPLIED unit as "patch applied" without its advisory (the state is built at `database.py:316`). Fix both in a separate commit, not this one.
5. **nit**: In `test/unit/webapps/galaxy/services/test_tool_security_service.py`, the constant `REVIEW_FINDING` is an advisory dict whose code is `partial_fix`. Rename it `REVIEW_FINDING_ADVISORY` (the name branch 2's tests use). Consider giving it a `review_finding` code and a matching `CODES` entry so the fixture looks like a real file.
6. **nit**: The error text at `model.py:388`, "security ops or advisories need a security upstream entry", could name the two ways out. For example: "security ops need a security upstream entry or collection_fix, and a security advisory needs one or review_finding". Optional.
7. **follow-up (database, local commit only)**: Once this lands, these database docs go stale. The "review-finding advisories load in Galaxy" row of `docs/format.md` "Known gaps vs design", the warning in `docs/authoring.md:289` ("Galaxy's model doesn't read the flag yet and would skip the file"), and `CHANGES.md:7` ("Galaxy's model doesn't read it yet") all need updating.
8. **nit**: The commit message of 362ebc01f14 says "Patch states and the assessment treat these advisories like any other security advisory, so they need no change". This is accurate, but if you act on item 1, mention the `fixed_in: none` handling there or in its own commit.

<details><summary>Full review</summary>

### Validation rule (branch 2, `lib/galaxy/tool_util/patches/model.py`)

- `needs_security_upstream = (has_security_ops and not collection_fix) or (advisory_kind == SECURITY and not review_finding)` matches John's decision. The `review_finding needs a security advisory` check runs before it, so a flag without an advisory, or with a compat advisory, gets its own message, and the tests cover both.
- The merged `_flag_only_true` validator with `ValidationInfo.field_name` is a clean reuse. Explicit `null`, `false`, `1`, `1.0` and `"true"` are all refused; pydantic does not validate the unset default, so omitting the flag still works.
- I checked these edge cases:
  - Advisory-only file: accepted with `upstream: []`.
  - Collection fix plus review-finding advisory: accepted, ops apply, and the state is `applied` with the advisory attached.
  - Mixed file with collection-fix security ops, compat ops and a security advisory: accepted. A compat advisory with the flag is refused.
  - Compat-kind file with a security-kind advisory and the flag: accepted. This is consistent with how Galaxy already resolves `advisory_kind` (the advisory's own kind wins).
  - Security ops without `collection_fix` but with the flag: still refused. This is the intended "flag does not exempt ops" rule, and it is tested.
  - Stacked on an upstream entry: accepted (item 2).
  - No `authoring: hand`: accepted (item 3).
- Should a runtime loader be strict? The database's lint is the authority on its own format. Galaxy enforces structural rules it depends on and some provenance rules (`collection_fix` needs `authoring: hand`). I would apply one principle to both flags rather than split them. The flag changes nothing at runtime, so strictness here is about catching drift between the database and Galaxy. Refusing an impossible shape is cheap. That is why item 2 leans to reject.

### Downstream behaviour

- `database.py` builds states from `patch.advisory` and `advisory_kind`, never from the flag. An advisory-only review-finding file yields one `advisory` state of kind security, `upstream: []`, `vulnerable: true`. With ops, an applied unit carries the advisory on its `applied` state; a mismatched or demoted unit adds a separate `advisory` state. The engine-level tests pin both.
- Branch 4: `static_findings._patched` and `patch_review` look only at APPLIED/MISMATCH states of kind security. An advisory-only file leaves `_patched` false. A collection fix with the flag now applies and sets `_patched`, which is the same as a collection fix without an advisory. No change is needed. The branch 4 refusal does not and should not read advisories.
- Tooling: `outstanding_advisories` includes `advisory` states with `vulnerable` true or `"unknown"` (a truthy string; the tests pin it deliberately). So advisory-only review-finding files, including the `info` codes, count as outstanding, as they should. An applied unit's advisory does not count (item 4, pre-existing). The chain engine and render use `advisories_outstanding` and `fixed_in`; `fixed_in: none` is the new wrinkle (item 1).
- `_generated` copies `patch.advisory.fixed_in` into generated advisories. The generated messages do not use `{fixed_in}`, so a mismatch on a collection fix carrying a review-finding advisory does not say "upgrade to none". The generated state's `fixed_in` is still "none", which feeds item 1's chain summary.
- No other place in `lib/`, `doc/`, `test/` or `client/` in the three worktrees serializes or documents `PatchFile`'s top-level fields besides `ToolPatchFileView`. Grepping for `collection_fix` finds only the model, the service view, the client view and their tests.

### Cherry-picks and rebase

- 3b442d8ad36 and 89bb6634c7e have the same +/- lines as d74349dea90 and fb2a48ed604, and they carry `-x` trailers.
- `git diff tool_security_tooling_pre_rebase_a12f78072a2 c95054a52c8` touches only `model.py` and `test_tool_patches.py`. `git range-diff` shows the two picks as the only new commits under the tooling commits.

### Tooling commits

- `ToolPatchFileView.review_finding: bool = False`, set by `bool(patch.review_finding)`, mirrors `collection_fix` exactly.
- `schema.ts`: the property sits in alphabetical order between `reproducibility_reason` and `sha256`, with title "Review Finding", `@default false` and a non-optional `boolean`. That matches how the generator renders `collection_fix` (a field with a default is marked required in the serialization schema). The edit is consistent.
- `ToolPatches.vue`: the new span is next to the `collection_fix` span. See item 2 for its wording when the flag is stacked on an upstream PR, and item 1 for "fixed in none".
- The baseline service tests (924e4dd998f) pin the pre-change view. `test_file_view_of_an_invalid_file` still holds after the change, because a security advisory without upstream or the flag is still refused. The tests call the private `ToolSecurityService._file_view`, which is acceptable for a pure function of a collection and a path.
- The vitest "leaves the review finding note off other files" test is borderline trivial, but cheap. The integration assertion `(collection_fix, review_finding) == (False, False)` checks that the field reaches the API, which the unit tests cannot.

### Tests and checks run

- Branch 2: `test/unit/tool_util/test_tool_patches.py`, 231 passed.
- Baseline commit d74349dea90 (extracted to a scratch tree): the four new baseline cases pass. The only failures in the file are two fixture-path tests unrelated to this change, caused by files missing from the partial extract.
- Tooling: `test_tool_security_service.py` and `test_tool_patches.py`, 239 passed. `ToolPatches.test.ts` under the pinned node version: 7 passed.
- mypy on `model.py` and `services/tool_security.py`: clean. ruff and black on the changed Python files: clean.

### Tests: quality

- New tests cover:
  - the flag accepted with `upstream: []`;
  - the flag combined with `collection_fix`, in a mixed file and in a compat file;
  - the flag stacked on an upstream entry;
  - non-`true` values;
  - the flag without an advisory, and with a compat advisory, in a plain and a mixed file;
  - security ops with the flag but without `collection_fix`;
  - engine-level advisory state, and ops applying in a collection fix with the flag.
- They are parametrized and reuse the existing fixtures (`security_doc`, `compat_doc`, `MIXED_COLLECTION_FIX`, `COLLECTION_FIX`).
- No tests were weakened. The baseline commits come first and pass before the change.

### Commit messages

- They are plain and accurate. The branch 2 message explains why the flag does not exempt ops and why it is not copied onto states. For 362ebc01f14, see item 8.

### Security

- None of this review's findings are security-sensitive, so no private report was written.

</details>
