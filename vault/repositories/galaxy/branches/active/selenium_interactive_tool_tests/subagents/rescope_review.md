# Review of the second scope expansion

A read-only review of the eight added tests found nothing blocking: two tests with a weak spot, one redundant helper, a misleading class name and some nits. I acted on all of them except one nit.

Acted on:

- **Command palette test depended on list order.** The palette's Available section is capped at eight and the sample tool configuration has eight visible interactive tools, so `interactivetool_simple` showed only because it comes first. The test now searches inside the scope.
- **Explore tab test had a wait that could not fail.** After the second search it waits for the matching tool before asserting the other is absent.
- **`_launched_tool_stopped_after` duplicated `@managed_history`**, which already cancels the history's jobs. Removed.
- **`StubbedEntryPoint` renamed to `EntryPointHandle`**: it also describes a really launched tool's entry point.
- **Comment on ports corrected**; list class docstring, selectors commit message, the card state's type and a confusing tuple unpacking tidied.

Not acted on:

- **Folding the card's link test into the launch test** to save one real job. One test per commit is the rule here, and the job costs a few seconds.

<details>
<summary>Details</summary>

Findings as reported:

1. Medium: `test_command_palette_lists_interactive_tools` finds `interactivetool_simple` only by list order (`PALETTE_LIMITS.section` is 8; `sample_tool_conf.xml` has 8 visible interactive tools).
2. Medium-low: in `test_dataset_explore_tab_lists_interactive_tools`, `any_input.wait_for_absent()` after the second search returns before the debounced query applies, since the previous search had removed every row.
3. Low-medium: `_launched_tool_stopped_after` repeats `managed_history`'s cleanup, and an error in its `finally` would replace the test's own failure.
4. Low: `StubbedEntryPoint` is a misnomer for a launched tool.
5. Low: the comment in `_add_entry_point` says ports must be distinct; `configure_entry_points` allows shared ports.
6. Nits: list class docstring; a second real launch for one link click; the selectors commit message's claim about text lookups; `state: string` could be a literal union; `explored, _ = (... for _ in range(2))`.

Checked and found fine:

- **Inert client change.** `data-entry-point-card-state` lands on the card's root, `state` is never spread onto an element, nothing styles or selects on it, and no Vitest snapshot is affected.
- **Tests fail without their behavior**, apart from findings 1 and 2. Nothing on the plan's "do not assert" lists is asserted.
- **Launch test timing.** Only the test configures the entry point, so the Starting window is stable; waits are far under the tool's 300 second sleep; a retry gets a new history.
- **Both backends.** Only shared APIs; all new selectors resolve; address checks hold for absolute and raw attribute values.
- **Commit hygiene.** Three helper commits, one test per test commit, the SSE commit last, helpers ahead of their users; the two-entry-point test is not inherited by the SSE class.
- **Tours.** None references a changed selector.
- No security findings.

</details>
