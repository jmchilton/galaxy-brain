# Original scope

[`issue_25451_runtime_output_filters_alt_original_scope`](https://github.com/jmchilton/galaxy/tree/issue_25451_runtime_output_filters_alt_original_scope) at `09ae206e15e`: the branch before the 2026-12-17 re-scope.

It has the shared filter check, map-over planning, and the editor's output list, hardened through test challenges and the Codex review.

Compared with the parent, it lacks:

- **"May be null" in the outputs preview.** A RUNTIME output is reported with the first job's format.
- **Connections in `build_module`.** The editor doesn't send a step's connections or refresh outputs when they change. While editing, every dataset input counts as unknown, so an output filtered on an unconnected optional dataset can be offered until the workflow is reloaded.
