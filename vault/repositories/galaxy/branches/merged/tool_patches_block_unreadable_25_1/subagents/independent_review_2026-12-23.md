# Independent review of `a958d2e2d35`, 2026-12-23

A read-only subagent reviewed the first commit. Verdict: the core works, not ready until the Tool Shed and index gaps are fixed. It didn't review the fixes below.

## Fixed

1. **Tool Shed operations.** A refused tool was missing from the list used to write `shed_tool_conf.xml` and the data manager config. An install lost its entry or wrote another tool's twice, and an update or activation where every tool was refused raised `UnboundLocalError`. The tool is now loaded once without patches, only to write its entries. The toolbox still refuses it, and a restart loads it when the file can be read.
2. **Malformed `expanded_sha256`** in a broken override (uppercase, truncated) no longer reads as "for other content", so the override blocks.
3. **Files the index refused** (dangling link, link outside the collection, not a regular file) stay indexed under their tool and block it. They are still never read.
4. **A `compat` file changed on disk since startup** no longer blocks. The log says to restart.
5. **A `mixed` file whose parts all say `compat` or `python2to3`** no longer blocks.
6. **A `compat` file holding an op marked `security`** blocks.
7. **Reloading one tool** whose file became unreadable removes the loaded copy and returns the reason.
8. The unrelated `galaxy.yml.sample` hunk is gone.

## Not changed

- A symlinked tool directory, and an override whose name isn't `@<12 or 40 hex digits>.yml`, are logged and ignored, so they don't block. Neither says which tool version or changeset it is for.
- An unreadable Mercurial dirstate means Galaxy can't tell which override applies. With no version file, the tool loads unpatched with a warning.
- After a failed reload, a data manager's entry in `app.data_managers` and a loaded converter in the datatypes registry stay until those are reloaded.
- A tool directory in a collection that Galaxy has no permission to read raises `PermissionError` while the collection loads. This predates the branch.
