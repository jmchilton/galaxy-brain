In a rule-based import of remote files, adding a column with "Add Column from Metadata" always fails, because both entries of its menu have names that the rule doesn't know.

What each entry does, for every source of rows that has the menu:

| Source of the rows | Entry | Result |
| --- | --- | --- |
| Remote files, including the FTP folder in **Rule-based Data Import** | URL | ❌ `Unknown metadata type [url]` |
| Remote files | URL (deferred) | ❌ `Unknown metadata type [url_deferred]` |
| FTP files (old upload window, up to 26.1) | Path | ✅ |
| History datasets | History ID (hid), Name | ✅ |
| Library datasets (up to 26.0) | Name | ✅ |
| Collection (Apply Rules) | Identifiers, indices, Tags | ✅ |

To see it:

1. Open **Rule-based Data Import**, choose **Datasets**, then **Remote Files**, then a folder with files in it. The builder starts with a column of URLs, which works.
2. Choose **Column** > **Add Column from Metadata**, select "URL" and click **Apply**.

The rule shows the error, every rule after it is skipped, and from 26.2 the import is disabled until the rule is removed or corrected. Up to 26.1 the button can stay enabled, and the import then runs without the column.

The URLs are in the table from the start, so most imports don't need the menu. But once the rule for that first column is removed, the menu can't bring it back. The user has to write `uri` into the JSON source of the rules, or start again. Editing the first rule shows a menu with nothing selected, and choosing "URL" there breaks the rule.

## Context

Remote files came to the rule builder in 🔀 #9888 (20.09), with `uri` in the rule and in the first column, but `url` in the menu. 🔀 #12533 (22.05) added "URL (deferred)". The menu entries and the rule are the same in 25.1, 26.0, 26.1, 26.2 and `dev`.

## Proposed Approach

Offer one entry, `uri`, labelled "URL", and drop "URL (deferred)". A remote file has only one URL, so the second entry could only add the same column again. Nothing that works is lost: whether a file is deferred is decided by the column definition ("URL" or "Deferred URL"), not by the column's source. The form doesn't offer "Deferred URL" for remote files today. That is a separate gap, and this change neither fixes it nor makes it worse.

<details><summary>Change and test</summary>

`metadataOptions` in `client/src/components/RuleCollectionBuilder.vue`:

```diff
 } else if (this.elementsType == "remote_files") {
-    metadataOptions["url"] = _l("URL");
-    metadataOptions["url_deferred"] = _l("URL (deferred)");
+    metadataOptions["uri"] = _l("URL");
```

A client unit test can mount the builder with a remote file, remove the first rule, add the column from the menu, and check that the URL is in the table and that there is no error. Going through every entry of the menu for every source would also catch the next wrong name.

</details>

## Alternative Approaches

Making the rule accept `url` and `url_deferred` would fix the menu too, but leave three names for one value. The first column already uses `uri`. No rules that ever worked have the other names. Up to 26.1 an import can start despite the error, so "Recently used rules" in a browser may contain one. It fails there today and would keep failing until the rule is edited or removed.
