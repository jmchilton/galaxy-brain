The main one-way risk is that this sets what a tool author's output `<filter>` means under map-over: a filtered element becomes a `null` `expression.json` dataset (or an empty or placeholder-filled collection) that workflows can come to depend on and that stays in histories.

<details><summary>Risk Details</summary>

- **Workflow and tool semantics.** An output dropped by a filter now looks like a step skipped by `when`. Workflows that use Filter null or pick_value on these outputs will rely on it, and changing the placeholder's datatype or contents later would break them.
- **Downstream jobs run on placeholders.** Consumers that previously met an empty element may now run on a `null` file with extension `expression.json`, and could produce misleading results rather than an obvious failure.
- **Runtime-discovered collections are represented differently.** They become empty collections, with nothing to mark them as filtered, while known structures keep their shape and hold `null` datasets.
- **Behavior depends on the first job.** If the first element's filter drops the output, there is still no implicit collection. Reordering the input can change whether users see placeholders or no output at all.
- **Persisted data.** Reverting the code would not remove placeholders already created, and existing collections with empty elements are not repaired; serializing one now raises a clearer error.
- **`Job.io_dicts` changes for all callers.** It now leaves out implicit collections even when `exclude_implicit_outputs` is false. This is easy to revert, but it reaches beyond filtered outputs.

</details>

<details><summary>Risk Review Advice</summary>

The main decision is whether "filtered for this element" should mean the same thing as "skipped by `when`". Please consider whether a `null` `expression.json` is the right long-term value for tool and workflow authors, and whether an empty collection is right for runtime-discovered outputs. #24154 makes a related choice for skipped jobs on release_26.1, so the two should agree.

The broader `Job.io_dicts` change also deserves a look: check that no caller using the default arguments depends on getting a map-over's implicit collections back.

</details>
