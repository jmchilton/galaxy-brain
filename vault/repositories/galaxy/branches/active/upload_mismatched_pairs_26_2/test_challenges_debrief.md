All new tests are still there and each one fails without its change; two component tests are simpler, and one unused test id is gone from the product code.

Run via Opus 5.6 at medium effort.

The first round is in [the earlier debrief](earlier_drafts/1/test_challenges_debrief.md). This round looked at what is new since then.

## Changed

- **Test of the builder for a single pair:** it now looks for the texts that users see. Two checks are gone. "No warning with one file" could not fail, and the order after the swap is already shown by the warning going away.
- **Test id `pair-problem` in `PairCollectionCreator.vue`:** removed, because nothing uses it now. The upload form keeps its own.
- **Preview test with names from a Galaxy download:** it uses `a_2` and `a_1`, so the pair is called `a`. Before, the test expected the odd name `a_R`. The same files are now used in both commits that touch this test, so the second commit only adds one check.

## Checked and kept

I broke the new code in ten small ways. Exactly one test noticed each break.

- **`wt_1_val_1` with `wt_1_val_2`:** this row fails when the names are not also compared with their `_val_` endings.
- **Clean names of pairs:** one test covers the preview and one covers the request. They test different code, so this is not a repeat.
- **Kept file names:** the test in `upload.test.ts` covers the cleaned-up names. The browser test covers that the server stores them.
- **API test:** it is a baseline test and was not changed.

No browser test was added for the builder for a single pair.

## Results

The client tests pass at each of the four commits that change the client (157 tests at the end). With the old code, the tests of the two naming commits and of the builder commit fail at their own checks. Prettier, ESLint, black, isort and ruff pass. The API test was not run.
