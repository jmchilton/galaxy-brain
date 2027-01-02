Run via Claude Opus 5.6 at medium effort.

- [x] What does the user see when it fails? Without this fix, an input called `Table` becomes `Table (2)` with no visible reason, and starring two outputs with the same name disables **Create Workflow**.
  <details>

  - **Inputs:** the number comes from an input that isn't checked, such as a deleted dataset. Renaming the input back to `Table` says "Input renamed", but it stays `Table (2)`.
  - **Outputs:** the button's tooltip says "Exposed output labels must be unique", although the user typed no label.
  - **If the server still refuses a name:** its error is shown in red at the top of the form, and the user can correct the name and try again. This is unchanged.

  </details>
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check, unchecked, star and rename things in the form, then look at the names it shows or sends.
  <details>

  - With the form of `release_26.2`, 12 of the 59 tests of the form fail. All 12 are new or changed on this branch.
  - I also broke the new form in six ways, one at a time. At least one test failed each time.
  - One new test, about mapped steps, passed with the old form at first. It was corrected, and is one of the 12 now.
  - `labels.test.ts` tests two small text functions directly.

  </details>
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, there is one, in the first commit.
  <details>

  It passes with the form of `release_26.2`. Later commits make it stricter and then remove it, because a browser test covers the same case.

  </details>
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Only the form that makes a new workflow from a history changes, not saved workflows or the server.
- [x] Who hits this in practice and what is the evidence? Someone who deletes a failed upload, uploads the file again under the same name, and extracts a workflow. It was seen once, when the steps of a Galaxy field guide were replayed on 26.2.rc1.
  <details>

  - **Evidence:** [finding 25](https://github.com/jmchilton/galaxy-field-guides/blob/main/docs/galaxy-findings.md) of the field guides, with a [screenshot](https://github.com/jmchilton/galaxy-field-guides/blob/main/runs/notebook-to-workflow/2026-12-27-replay-15/failure.png). That was an automated replay. There is no report from a user.
  - **Starred outputs:** nobody reported these. They were found while reviewing the first version of this fix. A browser test covers the case with two real runs of a tool on one dataset.
  - **Since when:** the numbers in input names are new in 26.2, which isn't released yet.

  </details>
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes, three. Each leaves part of the problem, or renames something the user didn't touch.
  <details>

  - **Name the checked inputs first, and keep all names in the list different:** the form would open with the right names. But after unchecking an input, its name would still be taken.
  - **Number from the top of the list each time:** checking one input could then rename another.
  - **Fix only the inputs:** this was the [first version](alts/original_scope.md), with about a third of the code. Starring two outputs with the same name would still disable the button.

  </details>
