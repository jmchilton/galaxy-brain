Run via gpt-6.2-sol at high effort.

Four findings on `2ff2881a5e8`, all confirmed in the code and all fixed by the restructure described in [thermo_nuclear_review.md](thermo_nuclear_review.md).

Not acted on:

- **A copy or create still opens the new page if the user has moved on meanwhile** (second half of finding 3). This was so before the branch, and the page they asked for is the one that opens.

<details><summary>Findings</summary>

1. **P1, invocation report copies lose the source report's edits** (`pageEditorStore.ts:162`). Fixed on the server.
2. **P1, the copy becomes editable while the URL still names the source page** (`PageEditorView.vue:214`). `createPage` no longer touches the open page, and the view shows a page only if its id matches the URL.
3. **P1, a copy started on a previous route can invalidate the current page load** (`pageEditorStore.ts:164`). `createPage` no longer supersedes page loads.
4. **P2, a departed preview can overwrite another history's last-opened notebook** (`HistoryPageView.vue:61`). Display-only views now clear the store when left, and a load remembers the history it was started for.

Codex's local sandbox failed to start, so it read the published branch instead of the worktree. It ran no tests.

</details>
