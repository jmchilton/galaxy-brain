Run via Claude Opus 5.6 at high effort.

# Thermo-nuclear review, third round

Nothing to change. Removing the last pairing step (`c797e084859`) answers the open question of the [second round](earlier_drafts/2/thermo_nuclear_review.md), and makes the code simpler.

## The pairing code now

- **One way to find a partner is left:** the same name, once the `_1` or `_2` is marked. The two functions that could be swapped for each other are gone, and so is the type for them.
- **The step can still be kept.** I dropped the commit in a scratch copy, and the one after it applied without a conflict.
- **All users of `pairing.ts` are fine without the step.** The forms for lists of pairs show files without a partner as not paired, and they can be paired by hand.

## One kind of right pair is lost

Names with the read in two places, such as `.../s5_R1/s5_R1.fastq.gz`, were paired if they had about 100 characters or more. Shorter ones never were. I don't think this needs code:

- Sample sheets only compare the file names, so they aren't affected.
- Galaxy names a file from a link after the last part of the link, so a dataset rarely has such a name.
- The filters `_R1.*_R1` and `_R2.*_R2` pair these files.

## Merging forward

The advice of the second round stands. On 26.0 to `dev`, no other file uses the removed functions, and no pairing test there needs the removed step. Take this branch's side in `pairing.ts`, and keep only one `filterRegExp`. I checked this by reading.

## Checks

- **Old and new code on 60,000 random lists of files:** the new code finds the same pairs, in the same order and with the same names. The pairs that only the old code found were all of different samples. These lists had no names with the read in two places.
- **15 kinds of names in 200 random orders:** only the two numbered lanes are wrong, as before.
- **6,000 files** take 0.2 seconds or less.
