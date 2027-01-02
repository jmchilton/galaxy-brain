# Codex review

Run via gpt-6.2-sol at high effort, on `d9e8be76016`, after the scope was expanded. The earlier review is in [`earlier_drafts/1`](earlier_drafts/1/codex_review.md). Codex got the diff and the surrounding files as text, because its shell doesn't work on this machine.

Two findings, both right but rare, no changes. In both cases an input starts empty that could have been filled, so the user has to choose once more. No wrong dataset is used.

- **Inputs with a tag filter.** The server filters by the tags of the original dataset, the form by those of its conversion. If the newest FASTA file has the tag and its existing conversion doesn't, the form skips the conversion, but the server still counts it. The two filters already differ without this branch.
- **A landing request that names a FASTA file for a table input**, when the file has been converted before. The form offers only the conversion, which has another id, so it doesn't find the requested one. Before, it then took the first option. That was the right file only if it was also the newest one. Now the input can stay empty instead.
