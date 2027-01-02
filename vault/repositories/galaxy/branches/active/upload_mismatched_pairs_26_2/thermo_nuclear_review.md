# Thermo-nuclear review

Run via Opus 5.6 at medium effort, on `ebca5c50e1c`. Approved after one fix, which is in [the review](subagents/rescope_review.md).

- **Done:** the preview works out each file's clean name once and uses it for both the pair name and the check.
- **Not done:** reading each name once into marks and texts, instead of making the names that fit and then splitting. The [first review](earlier_drafts/1/thermo_nuclear_review.md) asked for the opposite, the two give the same answers, and the current form says directly which names fit.
- **Left as it is:** `buildPairedElements` cleans each name twice. The pair needs a default name when a file has none, but the default must not be sent as a file name.
