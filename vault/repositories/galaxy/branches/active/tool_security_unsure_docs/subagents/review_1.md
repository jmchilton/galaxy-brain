# Review 1: the unsure account (normal review)

**What I acted on.** I acted on most of the should-fix items and most of the nits, in `2950734322c`. The reviewer found no false sentence, and confirmed consistency-report claims #8, #10, #13, #16 and #19 against branch 3's and branch 4's code.

Should-fix, acted on:
- **The two code lists.** The new codes list now points at the generated "Uncheckable codes" section for every case that gets a code. It also says where `uncheckable-template-code`'s shapes stop applying (#1, #3). Both lists are kept, see below.
- **Plain value.** The term no longer reads as "safe anywhere". A plain value is safe at an unchecked location and not in a tool with an uncheckable code. It names backticks. The heading is now "Terms" (#2).
- **`job_metadata_read`.** It is out of the followed list, which said the review is sure about it while a stricter per-job level refuses it. It stays in the per-job note (#4).
- **The per-job note.** It is split into three bullets (#5).
- **Branches 3 and 4 in branch 1's doc.** The two design columns, their notes and the kinds' design cells are optional, so a branch without a design renders the review's column only. The intro says the columns apply once the options exist (#6).
- **YAML tools.** The failed-review term says Galaxy's designs review YAML tools (#7).
- **Unchecked claims.** The checker now requires `--fail-on unchecked` and `--fail-on uncheckable` (through the CLI's `FailOn`) to fail exactly the examples of the matching kinds. It also requires that every reason an example gets has an entry (#9).

Nits, acted on:
- The uncheckable cell says a finding's rule can refuse first.
- The refusal after patching reviews Galaxy's own tools when a tool patch applies.
- "except a failed review" for the code term.
- Reason 3's shape reads as one claim and three causes.
- `_unsure_span()` with a clear error.
- `Answer` as a StrEnum.
- `rules_at_or_above`.

**What I did not act on, and why:**
- **Codes on the new spec cases (#8).** `sed_command_letters` and `perl_code_letters` have no `codes:`. I follow the findings-docs convention: new cases use only fields both the branch and the spec branch share, and the account's checker already fails if either stops giving `uncheckable-letters-are-code`. Adding `codes:` is a one-line port-time choice.
- **Merging the two code lists (#1).** The generated "Uncheckable codes" section comes from `docs.py`, which stays unchanged for the port to the spec branch. The account links to it instead.
- **Splitting the module.** The reviewer called it optional, and it is cohesive at its size.

<details>
<summary>Full review</summary>

The verdict was that the section is mostly accurate. The reviewer ran the CLI and branch 3's `_no_plain_value`, `unchecked_at` and `_cannot_check` over every spec tool, and read branch 4's `StaticReview`, `with_static_review` and `check_static_findings`. The table cells hold, with small exceptions.

Must-fix: none.

Should-fix:
1. The uncheckable codes are listed twice in `tool_security_review.md` (the new section and the old generated one), with different case lists.
2. The Plain value text says "safe in any template except where letters alone are code", which contradicts the codes. Its heading is wrong, and it misses the backtick.
3. `uncheckable-template-code`'s description lists `open()` and imports, while the followed list shows tools using them with no code.
4. `job_metadata_read` is listed as "sure", and the notes say `enforce_data` refuses it.
5. The third per-job note is hard to read.
6. The section documents branches 3 and 4 inside branch 1's doc. The fix is to make those parts optional, or say the columns apply once the options exist.
7. YAML tools: CLI "review failed" against Galaxy reviewing them.
8. The new spec cases don't pin their codes.
9. Most table claims are unchecked. The fix is to check the CLI column with `FailOn`. `UNCHECKED_REASONS` is hard-coded.

Nits:
- The uncheckable per-job cell.
- Own tools when a patch applies (branch 4).
- "except a failed review".
- Reason 3's "Or ... Or".
- The duplicated marker search.
- Bare kind strings.
- The `at_or_above` name clash.
- `main()` modes.

The design and tests were judged a clean extension of the findings-docs mechanism, with meaningful checks and negative tests.
</details>
