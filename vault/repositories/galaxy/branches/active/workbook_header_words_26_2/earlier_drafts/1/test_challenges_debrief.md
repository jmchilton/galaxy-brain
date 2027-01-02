# Test challenges

Run via Claude Opus 5.6 at low effort.

The branch now has fewer tests that repeat each other, and one new browser test for the workflow editor. All of its tests pass.

## Changes

- **Shared list of headers:** 110 new cases became 63.
    - Most of the dropped ones had the same words as another case, such as `URI` beside `uri`, or `SHA1-Sum` beside `SHA-1 Sum`. Others were more examples of the same mistake, such as `Phenotype` beside `Genotype`.
    - Nine cases that Galaxy already read correctly moved to the "Baseline tests" commit.
    - New: an empty header, which `(forward)` stood for, `FASTQ URL (reverse)` and `file_type`. Nothing checked "reverse", or an underscore inside a name, before.
- **Dropped a unit test:** extra link and identifier columns in a sample sheet. The browser test imports such a sheet and checks the content of the files.
- **Kept a unit test:** an extra `Genome` column can't replace a workflow's own column called `dbkey`. No browser test covers this.
- **New browser test:** in the workflow editor, a column called `Genome build` gets the message to choose another name, and `Genotype` doesn't. This check uses the TypeScript copy of the rule and had no test.
- **Client test of the list:** a failure now names the header.

## Is the shorter list as good?

Yes. I made 94 small mistakes in the rule and its names, one at a time. The shorter list finds each one that the longer list found, and two more.

Neither list finds these 24, which I left:

- **20:** a name such as `reference genome`, which must be the whole header, also counts as a part of one, or the other way around. Only the likely headers have a case for this.
- **4:** `hash sha1`, `hash sha256`, `hash sha512` or `galaxy file type` is missing from the accepted names. The first three are only needed for headers such as `Hash SHA-1 Sum`, and the same rule is tested with MD5.

## Results

| Tests | Result |
| --- | --- |
| Python: sample sheets, list of headers, examples in the code | 75 pass |
| Client: list of headers | pass |
| Three browser tests, Playwright | pass |
| The same three, Selenium with Chrome | pass |
| Python and TypeScript agree on 60,000 random headers | yes |

**Without the change:**

- The baseline cases pass with the old rule, in Python and TypeScript.
- All later cases fail with the old rule, except the empty header. It guards the new code. `constructor` fails only in TypeScript.
- The unit test fails because the workflow's value is replaced.
- The new browser test would fail at its last step, as the old rule reads `Genotype` as a file type. I didn't run that.
