```yaml
documents:
  - path: vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/implementation_debrief.md
    why: Measured cause of the clipped names, its clip assertion and Upload panel workaround; neither is on release_26.2 yet.
    load_when: Reproducing in a browser and writing the Selenium/Playwright test.
  - path: vault/repositories/galaxy/branches/active/issue_25617_sample_sheet_narrow_26_0/implementation_debrief.md
    why: Unmerged column minimum width and `set_window_size` on release_26.0; lists the merge-forward conflicts, including the paired builder.
    load_when: Picking how to set minimum widths, or avoiding conflicts with that branch.
  - path: vault/repositories/galaxy/branches/active/issue_25617_sample_sheet_narrow_26_0/subagents/normal_review.md
    why: AG Grid pitfalls with minimum widths (`defaultMinWidth`, late columns) and Selenium failing to see headers or cells scrolled or clipped out of view.
    load_when: Editing useAgGrid.ts and writing or reviewing the test.
  - path: vault/repositories/galaxy/branches/active/issue_25617_sample_sheet_narrow_26_0/scope_evaluation.md
    why: Argues against re-fitting grids on width changes because it discards widths the user dragged; this branch plans that re-fit.
    load_when: Designing or reviewing the re-fit on resize.
  - path: vault/repositories/galaxy/branches/active/selenium_paired_list_swapped_26_2/polish_debrief.md
    why: "Exact limits of Selenium's clipping rule (`overflow: hidden`, border box) and names still cut off with the panel closed."
    load_when: Choosing what the test asserts once names are ellipsized.
  - path: vault/repositories/galaxy/branches/merged/backport_24113_icon_listeners_26_2/implementation_debrief.md
    why: "#25552 gave the pair cell its GButtons and `data-description` names, fixed swap redrawing in the builder, and added the swap test."
    load_when: Changing the pair cell or checking swap, unpair and reset in a browser.
  - path: vault/repositories/galaxy/branches/active/ag_grid_36/implementation_debrief.md
    why: Unmerged dev upgrade that changes how this builder writes swaps and edits to rows, and how cell renderer styles apply.
    load_when: Judging merge-forward risk.
  - path: vault/research/Component - History Panel Selection and Collection Builders.md
    why: How a history selection reaches the paired builder and the Selenium helpers that open it; verified on dev, not the builder's internals.
    load_when: Reproducing the issue or writing the E2E test.
  - path: vault/research/Component - E2E Tests - Writing.md
    why: E2E structure, `SmartTarget` waits and screenshots; its upload methods are stale and it omits backend visibility differences.
    load_when: Writing the test.
  - path: vault/research/Component - Galaxy UI Buttons and Tooltips.md
    why: How `title` and tooltips behave and how E2E helpers read them.
    load_when: Adding `title` tooltips to the pair cell.
research_requests:
  - vault/agents/gx_research/todo/client_ag_grid_tables.md
  - vault/agents/gx_research/todo/e2e_backend_differences.md
```
