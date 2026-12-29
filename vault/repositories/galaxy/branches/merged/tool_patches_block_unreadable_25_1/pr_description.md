Follow-up to 🔀 #25233 - a tool whose security patch Galaxy can't read no longer loads without it.

An admin lists a tool patch collection to be protected by it. Today, when Galaxy can't read part of that collection, it logs an error and carries on, so the vulnerable tool stays usable. For example, a patch file that uses something only a later Galaxy knows, here a made-up `forbidden` check:

```yaml
kind: security
ops:
  - ...            # the fix
checks:
  - forbidden:     # a check type this Galaxy doesn't know
      path: command
      reason: The identifier must be cleaned.
```

| | Before | After |
| --- | --- | --- |
| **One patch file** Galaxy can't read | ❌ The tool loads without the fix, and users can run it | ✅ The tool isn't listed and can't be run |
| **A whole collection** Galaxy can't read | ❌ Galaxy starts, with every tool in it unpatched | ✅ Galaxy doesn't start |
| **What the admin sees** | An error naming the skipped file or collection, in the log | The tool or collection, the file and what to do, in the log. Blocked tools are also under *View Error Logs* |

This is what I argued for in [reply to Marius's review of #25233](https://github.com/galaxyproject/galaxy/pull/25233#issuecomment-7817208617): people using these patches expect to be protected by them, and if they aren't, the tool shouldn't be usable. ***Tool patching stays off until an admin lists a collection, and no tagged Galaxy release includes it yet, so this settles the rule before many servers depend on the other one.***

***Galaxy doesn't apply just the part of a file it can read, because a partly patched tool would look protected.*** In the example above, the check is there to show whether the fix worked. Without it, nobody learns that it didn't.

***A tool is blocked only when it might otherwise run without a security fix.*** A file that holds only `compat` or `python2to3` changes keeps an old tool working rather than protecting anyone, so without it the tool still loads. The exception is a broken one that keeps a later collection's security patch off the tool: that blocks it too. A broken file in a later collection doesn't block a tool that an earlier collection already has a file for. Other versions of a blocked tool still work, and as with any missing version, a request for the blocked one can fall back to another installed version.

***A patch Galaxy can read but doesn't apply is unchanged***: one that doesn't match the installed tool, or that a site setting holds back, still leaves the tool loading, with its patch state shown to admins.

<details><summary>What counts as a file Galaxy can't read</summary>

- broken YAML, or anything Galaxy's strict model of the file refuses, such as an unknown op or check
- a file that was removed or changed since Galaxy read the collection, unless it held only `compat` or `python2to3` changes before and after
- a link that is dangling or points outside the collection
- an override for the installed changeset that is broken, even when the version's own file is fine

Metadata Galaxy already ignores with a warning still doesn't matter. When Galaxy can't tell what kind of change a file holds, it assumes security.

</details>

<details><summary>Reloads and Tool Shed installs</summary>

- **Reloads and updates.** When a tool fails to load on a toolbox reload, Galaxy normally recovers it from its cache. For a blocked tool it instead drops every copy already loaded from that file, including data managers and datatype converters, so an old one can't be run.
- **Installs.** A Tool Shed repository with a blocked tool still installs, updates and activates. The tool's entries are written to the shed tool and data manager configs, so it loads after a restart once the file can be read. None of the tool's code runs to write them.

</details>

## Risks

The one-way part is the rule itself: once collections and admins rely on a bad file blocking its tool, loosening it would quietly remove protection.

<details><summary>Risk Details</summary>

- The first correct use of a new op or check type takes that tool offline on every older Galaxy that lists the collection, until the server is upgraded. Collections need a plan for older servers before they use one. The public collection's format docs still describe the old behaviour and need a matching change.
- One mistake in a collection can take a tool offline on every server that lists it. The collection's own lint has to catch it first.
- A new `format_version` stops servers that don't know it from starting once they pull that collection. They need to upgrade Galaxy or go back to an earlier version of the collection.
- Updating a collection under a running Galaxy blocks changed security files that a process hasn't read yet, until a restart. The docs already asked for a restart.
- A readable `compat` file in an earlier collection still keeps a later collection's security patch off the tool, as documented: listing a collection first is how a site overrides a later one.
- An override file whose name isn't `@<12 or 40 hex digits>.yml`, or a tool directory that is a link, is still logged and ignored, because Galaxy can't tell which tool version or changeset it is for. Likewise, when Galaxy can't read which changeset of a repository is installed, it can't pick an override, so a tool with only override files loads unpatched, with a warning.

</details>

<details><summary>Risk Review Advice</summary>

Look hardest at `_unreadable_result` and `_refuse_withheld_security_patch` in `lib/galaxy/tool_util/patches/database.py`, and `_may_be_security` in `collection.py`. Together they decide whether a tool is blocked, so a wrong answer there either leaves a tool unprotected or takes one offline. `_remove_tools_loaded_from` in `toolbox/base.py` is what stops an old copy being used.

Then consider whether refusing to start is right for every server that lists a collection, or only what we want for the public one.

</details>

## Merging forward

<details><summary>Conflicts and what to keep in 26.0, 26.1 and 26.2</summary>

From a trial merge and reading the code; the merged result hasn't been run.

**26.0 and 26.1**

- `lib/galaxy/datatypes/registry.py`: keep both sides. `remove_converters` is new here, and `load_datatype_converters_without_toolbox` and `_register_converter_tool` are new in 26.1. The type-checking imports need both `Tool` and `SetMetadataTool`.
- `test/unit/app/tools/test_toolbox.py` (26.1): keep both sides.

**26.2**

- `queue_worker.py` is now `queue_worker/__init__.py`, and git doesn't carry the change over. `_get_new_toolbox` must call `new_toolbox.adopt_data_manager_tools(app.toolbox.data_manager_tools)` instead of assigning `data_manager_tools`. Otherwise a reload brings back a blocked data manager.
- **The tool source index needs a change of its own.** In `tools/source_store/populator.py`, a partial populate keeps a file's old index entry when processing that file fails. With `use_cached_toolbox`, a tool that becomes blocked would then still be served from the index. On `UnreadableToolPatchError`, drop the entries with that `source_path`. Test it with a tool that was indexed before its patch file broke, and check that the reason still reaches *View Error Logs*.
- `ToolBox.create_tool` and `get_expanded_tool_source`: keep the store lookup from 26.2 and add `apply_patches`. With `apply_patches=False`, `CachedToolBox.create_tool` must parse the file instead of using the index.
- `get_repository_tools_tups`: keep the new loop and its `index_tool_files` call. Put `load_tool` and `materialize_tool` in a `try` that falls back to `load_tool_for_config` on `UnreadableToolPatchError`.
- `_remove_tools_loaded_from`: `CachedToolBox` also holds tools in `_cached_tools` and `_tool_object_cache`, so clear those for a blocked tool.
- `tool_util/patches/`: most conflicts are 26.2's newer type annotations. Take this branch's logic in that style, and keep `warn_exposed`, which 26.2 added to `database.py`.

</details>

## Context

Builds on 🔀 #25233. Developed with [John's Galaxy Brain Branch Factory](https://galaxy-brain.jmchilton.net/factory/galaxy-branches/).

## Human Review

(PUBLISHING_AGENT: Please include the contents of BRANCH_DIRECTORY/human_review.md before publishing this. If that file doesn't exist please double check that this PR should be published - if user confirms yes publish without this section.)

## Agentic Checks

### ✅ Second Frontier Model Review

<details><summary>Eight findings, all fixed. The main one: an old copy of a blocked tool could stay runnable.</summary>

After a Tool Shed update, or a second reload of one tool, a copy loaded earlier could still be found and run. The others were patch files that were judged harmless or skipped when they shouldn't be, and a blocked tool's code files running during an install.

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/tool_patches_block_unreadable_25_1/codex_review/). Run via gpt-6.3-astra.

</details>

### ✅ [John's Agentic Checklist](https://github.com/jmchilton/galaxy-brain/blob/main/vault/agents/_shared/gx_pr_checklists/GENERAL.md)

<details><summary>All items pass.</summary>

- [x] What does the user see when it fails? A blocked tool isn't listed, and running it says "Tool not found."; admins get the file, the collection and what to do in the log and error log. An unreadable collection stops startup, naming the path and the fix.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They assert loading, refusal and config entries, and more than 80 of them fail on `release_25.1`'s code.
- [x] Are baseline tests in their own leading commits (if applicable)? Not applicable: the change rewrites tests that pinned the old behaviour.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A

[Full report](https://galaxy-brain.jmchilton.net/repositories/galaxy/branches/tool_patches_block_unreadable_25_1/pr_checklist/). Run via claude-sonnet at medium effort.

</details>

## How to test the changes?

- [x] I've included appropriate [automated tests](https://docs.galaxyproject.org/en/latest/dev/writing_tests.html).

<details><summary>Tests</summary>

- `test/integration/test_tool_patches.py` starts Galaxy with a file like the one above: the tool isn't listed, running it fails, and admins are told why.
- `test/unit/tool_util/test_tool_patches.py` covers which files block a tool and which don't, with one collection and several, and the collections Galaxy refuses.
- `test/unit/app/tools/test_toolbox.py` covers toolbox and single-tool reloads, including copies left by earlier reloads, data managers, converters and other versions of the tool.
- `test/unit/tool_shed/test_tool_panel_manager.py` installs one blocked and one working tool and checks that both config entries are written, does the same for a blocked data manager, and updates a loaded tool to a blocked one.

</details>

## License
- [x] I agree to license these and all my past contributions to the core galaxy codebase under the [MIT license](https://opensource.org/licenses/MIT).
