Four of Codex's five findings were confirmed and fixed; the fifth is a bug that was there before this branch, left for the scope evaluation.

Model: gpt-6.3-astra. Codex's local sandbox failed to start, so it reviewed the pushed head `56acc51099e` on GitHub (101 files). It did not see the later local commits, which mostly change tests and add `data-description` hooks, and it ran no tests.

## Not acted on

- Dropping a dataset on the activity bar never inserts its shortcut. Confirmed, but the same on dev: `onDragOver` reads an id from `.activity-item`, and that id has been on the link inside it since `40360da055a`. Only correcting the lookup would lose data, because the handler writes the list of available activities back over the full stored list.

<details><summary>Full review</summary>

| Severity | Finding | Verdict |
| --- | --- | --- |
| P1 | `ActivityItem.vue`: the activity bar's drop handler can't identify the activity under the pointer | Confirmed, not from this branch. Left for the scope evaluation. |
| P1 | `LibraryFolder.vue`: "(more)" also selects the row | Confirmed. A mouse click already did this on dev; the new button made it reachable with Space. The click now stops at the button. |
| P2 | `ContentItem.vue`: converted items can't be opened from the keyboard | Confirmed. Enter was ignored on dev too, but this branch's button is out of the tab order because the item is meant to handle the keys. Items now handle keys pressed on themselves only, converted items included. |
| P2 | `GTable.vue`: `hideLabel` still shows the label in stacked tables | Confirmed. No current table combines the two. Stacked rows now leave a hidden label out. |
| P3 | `RemoteFilesUpload.vue` and `RemoteFileBrowserContent.vue` define the same columns | Confirmed. Both use `remoteFileBrowserFields()`. |

The fixes for `LibraryFolder`, `ContentItem` and `GTable` each have a unit test that fails without the fix.

</details>
