# Codex review

Run via gpt-6.3-astra (Codex CLI, read-only). Codex reported no reasoning effort.

Codex reviewed `2920c747ec5..defd9516828`. Its local sandbox failed to start, so it read the same commit from the fork on GitHub.

I fixed three of the four findings in `09ae206e15e`:

- **Linked and multiplied batches.** A batch of plain values next to a mapped collection gives each job its own value. Output planning now counts it as unknown, via `batched_input_names` in `lib/galaxy/tools/parameters/meta.py`. Added API test `test_map_over_with_output_filter_on_linked_batch`.
- **`dict()` copies.** `dict(state)` and `{**state}` no longer copy the unknown sentinel past the check: `_PartiallyKnownValues` overrides `__iter__`, which turns off CPython's fast copy path.
- **`items()` and `values()`.** They return real dict views again, so a filter on fully known state reads it as the job does.

Not acted on here:

- **Editing the form exposes outputs ruled out by an unconnected optional dataset.** Confirmed. The scope evaluation recommends the same fix: send the step's connections in `build_module` and refresh outputs when connections change. That makes it part of the re-scope, not a fix on the original scope.

<details><summary>Findings</summary>

1. P1 (certain), `lib/galaxy/tools/execute.py`, `unknown_inputs`: an ordinary linked batch next to a mapped HDCA varies between jobs, but `decide_output` treats it as fixed. With `produce_out_1` batched `[false, true]`, planning drops `out_1` and the second job's output has no collection. CONFIRMED (`tools/parameters/meta.py` `_meta_value_classifier` makes such a batch MATCHED, and only collections go into `CollectionsToMatch`).
2. P1 (certain), `lib/galaxy/workflow/modules.py`: on the form path (`build_module`, no `input_connections`) every dataset input counts as unknown, while a reload counts an unconnected one as `None`. Take a filter `input is not None` on an unconnected optional input: editing an unrelated field makes the editor offer the output, and mapping drops it (`output_not_found`). CONFIRMED; needs the client to send connections.
3. P2 (certain), `execution_helpers.py`: `dict(existing_dict_subclass)` copies the entries without the overridden methods, so `dict(opts)['flag'] is True` drops the output. CONFIRMED by experiment, then fixed.
4. P2 (certain), `execution_helpers.py`: `items()` returned a list, so `opts.items() == {('mode', 'yes')}` differed from the job. CONFIRMED, then fixed.

Coverage note: the sandbox failed to start, so Codex couldn't run tests. It read the GitHub copy of the branch, which matched local HEAD at the time.

</details>
