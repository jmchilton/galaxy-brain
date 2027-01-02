# Thermo-nuclear review

Run via Opus 5.6 at medium effort, on `4f1ea33bb2f`. No blockers.

- **The check is now easier to follow.** It makes the names that the other file could have and compares them, instead of comparing lists of parts. The reviewer ran both versions on 3 million random pairs of names and got the same answers.
- **`findPairProblem` takes two names,** not two objects.
- **Not changed:** pairing by `2 * index` appears in three places. Two of them are older, and they pair different things.

The reviewer calls `pairing.ts` the right place for the check, and `getUploadName` a good step.
