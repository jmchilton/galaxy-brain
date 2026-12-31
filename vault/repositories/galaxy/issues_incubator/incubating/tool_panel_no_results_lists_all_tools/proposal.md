# Tool panel shows every tool under "No results found"

When a tool panel search or the favorites filter matches nothing, the panel says "No results found" and then lists the whole toolbox.

```text
 Today                          Expected
┌──────────────────────────┐   ┌──────────────────────────┐
│ [ zzqqxxnomatch        ] │   │ [ zzqqxxnomatch        ] │
│ ⚠ No results found       │   │ ⚠ No results found       │
│ Get Data                 │   │                          │
│ Send Data                │   │                          │
│ Collection Operations    │   │                          │
│ ... every other section  │   │                          │
└──────────────────────────┘   └──────────────────────────┘
```

The list looks like search results, but it isn't filtered at all. The favorites filter is the most confusing case: "Show favorites" shows every tool, with `#favorites` still in the search box.

| No matches in | Search text | `#favorites` |
| --- | --- | --- |
| "My Tools" panel view | empty list ✅ | empty list ✅ |
| Tool panel, other views | every tool ❌ | every tool ❌ |
| Workflow editor, other views | every tool ❌ | every tool ❌ |

To reproduce, use any view except "My Tools" and search the tool panel for `zzqqxxnomatch`. For favorites, log in with no favorite tools and click the star at the top of the panel, or turn the filter on and then remove your last favorite.

## Context

This is long-standing behavior, not a regression: 23.1 already did it, and a comment in the current code describes it as the default. The "My Tools" view, added in 🔀 #21600, shows an empty list instead, so the views now disagree. Noticed while writing favorites tests on 🌿 [`selenium_tool_form_tests`](https://github.com/jmchilton/galaxy/tree/selenium_tool_form_tests).

## Proposed Approach

Show an empty list in every view once a search finishes without matches, and keep it empty while the next search runs. The full toolbox still shows when the search box is empty or the search term is too short.

<details><summary>Details</summary>

In `client/src/components/Panels/ToolBox.vue`, `localPanel` returns `{}` without results only for "My Tools" (`props.favoritesDefault`), and otherwise falls through to `localSectionsById`, the full panel. It could also return `{}` when the last search had no matches.

`onResults` can record that: it gets an empty array for no matches, and `null` when the search is cleared or too short. Checking `queryFinished` in `localPanel` instead would make the full toolbox flash on each change to a search that still has no matches, because `queryFinished` is false while a search is pending.

</details>

## Alternative Approaches

We could keep the full list and label it, for example "No results found. Showing all tools." That keeps browsing one step closer, but clearing the search already does that, and it makes little sense for favorites. A favorites-specific message, such as "You have no favorite tools yet", would be a good addition to the empty list.
