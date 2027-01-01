Run via Claude Opus 5.6.

# Review after the rescope

**What was done.** Findings 1 to 3 are fixed, in the commit that was reviewed.

- **1:** with a pair indicator, the message no longer offers filtering as an equal choice. It says that the pairs will be incomplete.
- **2:** a Collection Name column that is empty in every row gets its own message, which says to remove the definition and enter a name.
- **3:** a repeated message is shown once.
- **Optional, done:** a row is also named by its Name column, and links aren't checked for datasets that are in Galaxy already.
- **Optional, left:** tests for the two small parts, as the review says.
- **Left for their own issues:** the parser making a pair of a sample without a second link, and the misspelled `hash_sha515`.

<details><summary>Full review</summary>

Reviewed `a8120bf2f91...947b65f3566`, all six commits, the last one closest. The code does what it says. Three kinds of import that the base sent are now refused: collections without a name (2, and the decision below), and a failed rule that nothing uses. All are meant, and each can still be made after a small correction. The main problem is the message: in two cases its advice leads people the wrong way. I'd fix 1 and 2 before the PR. Both are about wording.

**How it was checked.** "Ran" means one of these. Everything else was only read.

- A temporary Jest file that mounts the form of the base and of HEAD with the same input and compares messages, button state and request. It is removed from the worktree and kept in `/var/tmp/empty_list_identifier/rescope_review/`, with its output in `scen.txt`.
- Galaxy's own workbook templates, filled in and read by the real parser, as input for that file.
- Galaxy's code that stores the results of an import, called directly, for incomplete pairs.
- The branch's own tests against ten versions of the form, each with one part of the change taken out.

No server, browser, E2E test, build, ESLint or `vue-tsc`.

## Problems

### 1. Medium: for a pair without a second link, the advice to filter gives an incomplete pair, silently

`client/src/components/RuleCollectionBuilder.vue:1168-1187`, `columnsToFill` and `emptyCellMessages`

This is the case the rescope debrief gives as a reason for the link check: the template for paired or unpaired lists, with the optional second link left empty.

- **Ran:** the message is "Column A has no link in row 4 (b, 2). Add the missing links to your data or filter out these rows."
- **Ran:** after an emptiness filter on that column the message is gone and the button is enabled. The form then sends a `list:paired` collection in which sample `b` has only `forward`. The parser always makes this template `list:paired`, so the optional pairing is already lost.
- **Ran:** storing that gives a collection in state `ok` with an incomplete pair, and no message.
- **Ran:** if the person maps "Optional Paired-end Indicator" instead, `list:paired_or_unpaired` is stored with sample `b` **empty**: the file isn't in the collection. Also `ok`, also without a message.

The filter and both results are the same on the base. What's new is that the form now tells people to do this. On the base the import was refused after the click. The scope evaluation says this wasn't tried.

**Fix here:** when a paired indicator is mapped, don't suggest filtering as an equal choice for a missing link. For example: "Add the missing links to your data. If you filter out these rows, their samples are imported as incomplete pairs."

**Separate issue:** the parser should make such a sample `unpaired` and keep the collection type, and the form should turn a lone `forward` into `unpaired`, as its help text promises. `updateUnpairedIdentifiers` looks for `elements["forward"]`, but `elements` is a list, so it never finds one.

### 2. Medium: if the whole Collection Name column is empty, the advice can't work

Same place.

The template for several collections has a Collection Name column. Someone with one collection can leave it empty.

- **Ran,** with each of the five collection types: on the base the import is sent, with one collection named `""`. Now it is refused, and every row is named. Filtering them out leaves nothing to import.
- **Ran:** removing the Collection Name definition and typing a name in the form works. The message doesn't say so.

Refusing is right. **Fix:** if all rows lack a collection name, say "Column C has no collection names. Add them to your data, or remove the Collection Name definition and enter a name below."

### 3. Low: the same message can appear twice, with a Vue warning

`RuleCollectionBuilder.vue:1168`, and the `v-for` at line 29 that uses the message as its key

A new definition starts on column A. If column A is the URL and has an empty cell, adding "Deferred URL" gives the same line twice until one is removed.

- **Ran:** two identical messages and "Duplicate keys detected" from Vue.
- **Read:** the same happens if a paired indicator is added while column A is the list identifier.

**Fix:** leave out repeated messages, for example `messages.push(...new Set(this.emptyCellMessages))`.

## Decision to confirm

**Existing datasets with an empty collection name are now refused too.** Ran: on the base, two datasets of which one has no collection name give two collections, one of them named `""`. I agree with refusing it, but it isn't an import by link, so the PR should mention it. I didn't run what the server makes of that name.

## Optional

- **Name the row by its Name column.** For separate datasets, a row without a link is only "row 2", even if the Name column says "two" (the branch's own test has this case). `describeRow` (line 1629) could also look at the `name` definition.
- **Link check for existing datasets.** Ran: if their rules contain a URL definition, which is ignored there, an empty cell in it now blocks the button. The menu doesn't offer that definition, so it takes hand-written or reused rules. Checking links only when `!exisistingDatasets` would avoid it.
- **Two small parts that no test covers.** All tests still pass if the collection name is checked without a list identifier, or if an FTP path is called a "link". I wouldn't add tests just for that.

## Checked, no problem found

- **Every way in (ran):** the templates for separate datasets and for all five collection types, with and without collection names; FTP and remote files, each for collections and for datasets; history datasets; library datasets; Apply Rules without a collection, as in the workflow editor. With filled cells, base and HEAD send the same thing (requests compared up to 420 characters).
- **Separate datasets** with an empty Collection Name or Name are still accepted (ran).
- **Empty links never worked (read):** the form sends `http://`. The scope evaluation ran the server's check on that, and it refused it. An empty FTP path isn't found.
- **Several empty columns in one row (ran):** one message for each column, in the order identifier, collection name, link. A row with nothing in it is named by position only. That's clear enough.
- **Failed rules (ran):** a failed rule now blocks the import even if nothing uses its column. The base let it through, because Vue didn't notice the error. This is meant, and the commit message says so.
- **Vue 2 (ran):** adding a filter updates the message and the button, and so does removing a definition.
- **Readers of `rule.error`, `rule.warn` and `applyRules` (searched in `client/src`):** the form, both rule lists and `Form/utilities.js`. None was missed. `RulesDisplay` still shows an empty list for a value without rules (ran).
- **Mapped columns that don't exist:** the same comparison as the one that ran after the click on the base, so it refuses nothing new.
- **Tests (ran):** taking out the collection name check, the link check, naming by identifier, filling up short rows, replacing the edited rule, the missing column check, the exception for Apply Rules, or the first event to the wizard each makes the test meant for it fail. By reading, the new test in `utilities.test.js` also fails on the base.

## Seen on the way, not part of this branch

`_datasetFor` (line 1945) looks for `hash_sha515` instead of `hash_sha512`, so a SHA512 column is ignored without a message (read). It's older than the branch and needs its own issue.

</details>
