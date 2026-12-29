# galaxy#25616 — Text typed right after opening a notebook or report editor is silently erased

[Issue](https://github.com/galaxyproject/galaxy/issues/25616)

The history notebook and invocation report editor is mounted twice on every open, so the page is fetched twice and the second answer replaces what was typed. **Recommendation:** post as it stands (`kind/bug`); a failing vitest and browser runs back it.
