The list of names in `pairing.test.ts` is shorter and covers more, one component test that could not fail was fixed, and no product code changed.

Run via Opus 5.6 at medium effort.

## Changed

I broke `findPairProblem` in 26 small ways and looked at which rows noticed.

- **Removed 15 rows** that noticed nothing another row didn't, such as `S1_R2` with `S2_R2`, `wt_1_1` with `wt_2_2` and `1.bed` with `2.bed`.
- **Added 6 rows** for breaks that no row noticed:
  - `sample1.fastq` with `sample2.fastq`, and two files called `quant.sf`: no warning.
  - `S1_R1.fastq.gz` with `S1_R2.fastq`, and `S1_Forward_1` with `S1_Reverse_1`: no warning.
  - `donor1_R1` with `donor2_R1`, and `R10_R1` with `R11_R1`: warning.
- **The test with names from a Galaxy download** expected no warning, so it also passed without the feature. It now uses a swapped pair and expects "may be swapped".

## Not changed

- **Two breaks are still not noticed:** comparing the number of parts, and checking both names for a mark. I found no realistic names that show the difference.
- **The component test for the marks** overlaps with the browser test, but only it covers a swapped pair and the text at each pair.
- **The test in `upload.test.ts`** is the only one for cleaned-up names in the request.
- **The API test** is a baseline test, uses the existing helpers and isn't covered elsewhere. By reading, it doesn't depend on the other two commits; I didn't run it.
- No test uses mocks or fakes layout.

## To know

`S1_R1_1` with `S1_R2_2` gets "may not belong together", because two marks differ. If the last number repeats the read, that is a false alarm. No test fixes this behaviour.

## Results

The two changed client test files pass (56 tests). Prettier, ESLint, black, isort and ruff pass. The changed browser test was **not run** after the change; the coordinator runs it.
