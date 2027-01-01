Run via Claude Opus 5.6 at high effort.

# Thermo-nuclear review, second round

Reviewed `f6fef4f38d6`, after the re-scope. Three findings are fixed in two commits, and one question is open. The [first round](../1/thermo_nuclear_review.md) covered the rest of the sample sheet code, and I found nothing new there.

## Changed

1. **Pairing was more complicated than what it does** (`4f60e7a31ec`). Nearly all pairs have the same name once the `_1` or `_2` is marked. The code found them by giving each file a score against all others, and took files out of two lists while going through them. Now files are grouped by that name. `pairing.ts` is 85 lines shorter. All results stay the same. The commit can be dropped on its own.
2. **Files were still paired across folders for some links** (`65bdcb066cf`). In `get?f=/s1/reads_1.fq` the folder is in the query, and the form cut that off. It now takes the folder from just before the file name. A test covers it, and failed before.
3. **One test worked out its expected result with a condition.** The results are written out now.

## Question for John

**Should the last pairing step go?** If files are left over, Galaxy also pairs names that are 99% the same. This is old. I'd remove it in a small separate commit.

- It makes wrong pairs when the right partner is missing:
  - `SRR100_1.fastq` with `SRR1000_2.fastq`, named `SRR10000`
  - `s11_1.fq` with `s1_2.fq`, named `s11`
  - two links of over 100 characters that end in `s5_1.fq` and `s6_2.fq`, named `s`
- It is slow: nearly all of the 3 seconds that 3,000 files without partners take.
- What would be lost: pairs with names of about 100 characters or more that differ in one more character than the read.

It stays for now, because removing it changes what users of 25.1 get.

## Merging forward

- **26.1, 26.2 and `dev`: git leaves two functions named `filterRegExp` in `pairing.ts`, without a conflict.** Make them one: return `MATCH_NOTHING` if the filter isn't valid, and otherwise use this branch's line.
- Take this branch's side of the conflicts in `pairing.ts`. I tried both for `pairing.ts` from 26.2, and the pairing tests of both branches pass, run with Jest in this worktree.
- 26.0 has no conflict in `pairing.ts`.
- The browser test file conflicts on 26.0 and 26.1. The sheet's own files conflict on 26.2 and `dev`, as the first round describes.

## Checks

- The old and new pairing gave the same pairs, order and names in 180,000 random cases with 174,000 pairs. They include folders, files that match both filters, and custom filters that are regular expressions or empty.
- The 15 kinds of names in the [Codex review's](codex_review.md) comparison give the same counts as before. Only the two numbered lanes are wrong.
- The component tests of `Collections` and `Landing` pass (53), and `vue-tsc`, ESLint and prettier.
- I didn't run the browser tests. Their helpers needed no change.
