# Codex review

Run via gpt-6.2-sol at high effort, on `2bc5b95a342`. Codex got the diff and the surrounding files as text, because its shell doesn't work on this machine.

Two findings, no changes.

- **A landing request that sets one input can leave the other one empty although they would differ.** Example: the request puts the older table in `results`, and the newest table fits `counts`. The server doesn't know the request when it compares, so `counts` starts empty. This is what the [proposal](../../../../../issues_incubator/incubating/run_form_same_dataset_several_inputs/proposal.md) says should happen, and it costs one choice. It is a question for the scope evaluation and for John.
- **On a rerun, the expanded form starts both inputs empty if they held the same dataset.** True, but that form ignores the values of the first run altogether ([#24176](https://github.com/galaxyproject/galaxy/issues/24176)). Before, it showed the newest dataset, which was only by chance the one that was used. An empty input is the safer start until #24176 is fixed.
