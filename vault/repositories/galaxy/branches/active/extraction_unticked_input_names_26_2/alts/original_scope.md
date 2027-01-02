# Original scope: names of inputs only

[`extraction_unticked_input_names_26_2_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/extraction_unticked_input_names_26_2_alt_original_scope) at `23ce13063ee`, on `release_26.2` at `11dcd0b704f`.

It does what the [prepared issue](../../../../issues_incubator/incubating/extraction_unticked_input_takes_name/index.md) asks: an input gets a number only if another checked input, or a checked step's label, has its name.

Compared with the branch, it leaves out:

- **Starred outputs with the same label.** Starring the outputs of two runs of a tool on one dataset still disables **Create Workflow**.
- **The message after a rename that added a number.** The form only says "Input renamed".

Its reviews are in [`earlier_drafts/1`](../earlier_drafts/1/scope_evaluation.md).
