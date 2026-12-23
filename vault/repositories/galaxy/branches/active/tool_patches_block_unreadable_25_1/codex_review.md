Run via gpt-6.3-astra (Codex reported reasoning effort: none).

**Acted on:** seven of eight findings on `e99a6ab5957` were confirmed and fixed in `316d4258390`. The eighth, a duplicated hash pattern, was tidied too.

- **An old copy survived a Tool Shed update.** An update to a version with an unreadable patch file refused the new tool but left the loaded one runnable.
- **An old copy survived a second reload.** Each reload registers another copy under the tool's old id, and only one was removed. Refusing a file now drops every copy loaded from it, from the toolbox and the tool cache, wherever the refusal happens.
- **A refused tool's code files ran.** Galaxy loads a refused tool once to write its config entries, and that ran its `<code>` files. It no longer does.
- **A security file could be swapped for a compat one.** If a file changed after startup, Galaxy judged it by the new content. It now also remembers whether the original may have held a security change.
- **A broken `patches` directory read as an empty collection.** A broken link, or a file in its place, now refuses the collection.
- **Some bad YAML escaped the check.** `!!bool maybe` raised a `KeyError`. It now counts as unreadable.
- **A null op in a `mixed` file was ignored** when deciding whether the file may hold a security change. It now blocks.

Each fix has a test. The ones for the two old copies, the tool cache and the code files were confirmed to fail with the fix turned off, and the patch file cases were reproduced before fixing.

Codex's sandbox can't run commands on this host, so it read the branch through GitHub and the supplied diff, and ran no tests. It hasn't seen the fixes.
