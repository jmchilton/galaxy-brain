# Review of the re-scope

Run via Claude Opus 5.6 at high effort, in a fresh subagent. It ran the old and new pairing side by side on about 30 kinds of names in many orders, and found a serious fault in the first version of the fix. That's fixed.

## Acted on

- **Names with the read in front of another number got worse.** `reads_1_sample_1` to `reads_2_sample_24` were paired correctly before, and 12 of 24 wrongly after the fix, because it always tried the last `_1` or `_2` first. Galaxy now tries both readings and uses the one that pairs more files.
- **The test for such names had only one sample,** so it couldn't fail. It has 24 now, and there is one with dates.
- **Slow with many files that don't match.** What is left of a name is worked out once per file now. 3,000 files without partners take 3.5 s, compared with 4.4 s before the branch.

## Not acted on

- **Some names can be read both ways.** `reads_1_lane_1`, `reads_1_lane_2`, `reads_2_lane_1` and `reads_2_lane_2` have the same pattern as two samples with two reads each: `s_1_1`, `s_1_2`, `s_2_1`, `s_2_2`. Both readings pair all files. Galaxy used the first number, and now uses the last, because names that end in the read are much more common. So the lanes are paired wrongly now, and the samples correctly. The links are visible in the sheet, and the pairs can be changed in the list builders.
- **Import goes ahead when a typed name is refused.** If someone types a name that another row has and clicks **Import** at once, a message says so, the old name returns, and the sheet is imported with it. Before, the typed name was left out without a message.
- **`auto_pair` in Python** doesn't do the same. Only its own test uses it.

## Fine

Names of pairs only changed where they were wrong. Custom filters, also as regular expressions, work. Lists to choose from in cells aren't closed too early. Merging forward adds one conflict, in `pairing.ts` on 26.2 and `dev`.
