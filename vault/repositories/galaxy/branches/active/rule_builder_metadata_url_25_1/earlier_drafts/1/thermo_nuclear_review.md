Run via opus at default effort.

**Result:** nothing to change. Reviewed `3df7aa2333e` against `origin/release_25.1` by reading; no tests were run.

## The fix

It removes a line and a concept. The menu now uses the name that the rule and the default first column already use. There is no new branch, helper or special case. `RuleCollectionBuilder.vue` is far too long (2145 lines), but this branch makes it one line shorter.

The four other open branches that change this file don't touch the menu or the default rules, so this fix shouldn't conflict with them.

## Could the structure prevent this mistake?

The names of the metadata are written in three places:

1. the default rules in `data()`
2. the menu in `metadataOptions()`
3. the names that `add_column_metadata` accepts in `rule-definitions.js`

The default rules and the rule agreed on `uri`. Only the menu was wrong.

**The best small change:** for the four simple sources (FTP, remote files, library datasets, datasets), the default rules are exactly the entries of the menu, in the same order. One table could supply both:

```js
const METADATA_LABELS = {
    datasets: { hid: _l("History ID (hid)"), name: _l("Name") },
    ftp: { path: _l("Path") },
    library_datasets: { name: _l("Name") },
    remote_files: { uri: _l("URL") },
};
```

It would replace four branches in each of the two functions. A wrong name would then break the first column as soon as the builder opens, instead of waiting in a menu that few people use. It makes the mistake obvious, not impossible, because the rule keeps its own list.

**Not worth it here.** It rewrites working default rules on an old release to prevent something the new test already catches. It would also assume that every entry of the menu should be a default column, which is true today but isn't a rule. It is a fair cleanup for `dev`, if someone works on this part of the file anyway.

**Other ideas, both worse:**

- Letting the rule accept any name: a wrong name would give empty cells instead of the clear "Unknown metadata type" error.
- Sharing only a list of names between the menu and the rule: the menu still has to choose names for each source, so a valid name could still be offered for the wrong source.

## The test

It is the cheap way to catch this, and it is in the right place. It goes through the real menu and rule for every source, so the next wrong name fails. One table of cases with three short helpers is easy to read, and nothing in it needs to be split or shared.
