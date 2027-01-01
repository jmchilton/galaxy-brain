Run via Claude Opus 5.6 at high effort.

# Scope evaluation

**Recommendation: expand, by two small commits.** First, report unknown pair indicators, repeated pair indicators and repeated identifiers in any kind of list **before the click**, like the problems the branch already reports. The grouping it adds makes this about 30 lines. Second, let Apply Rules name a lone forward file `unpaired` also when the result is a single `paired_or_unpaired` collection. That is about five lines on the server, and today the file is lost there without a message. Everything else stays out. If only one is wanted, take the first.

Reviewed: `41ee2dc2dd0..1e3cd7b708f`, 6 commits.

## Possible Decompositions

The branch adds 534 lines and removes 146. About 180 of the added lines are code and help text, the rest tests. In landing order:

| | Commit | Lines (+/-) | Needs |
| --- | --- | --- | --- |
| 1 | `93542f569c7` Baseline tests | 187 / 0 | – |
| 2 | `ddc896bfbf7` Refactoring: indicators in one place | 37 / 16 | 1 |
| 3 | `672451e23c1` Refactoring: group the rows first | 95 / 111 | 2 |
| 4 | `c63b9cd45c3` A failed rule disables the button | 22 / 8 | – |
| 5 | `b65752decb4` The list of problems stays visible | 1 / 1 | – |
| 6 | `1e3cd7b708f` The fix | 222 / 40 | 2 to 5 |
| 7 | *If expanded:* repeated and unknown values before the click | about 30 / 15, plus tests | 3 to 6 |
| 8 | *If expanded:* Apply Rules without a list | about 5 / 2, plus a test | – |

- **One PR,** reviewed by commit.
- **Two PRs:** 1 to 5 (refactorings and the form's own checks), then 6 to 8 (what happens to the files).
- **Without 4:** `rule_builder_empty_identifiers_25_1` has a fuller version of it. If that branch lands first, 4 can go. 5 isn't in that branch.

## As implemented

A lone forward file becomes `unpaired`, for links and history datasets, at any depth. Samples that don't fit together are named before the click. Lists of pairs can be built from history datasets.

| Pros | Cons |
| --- | --- |
| <ul><li>Fixes the form's part of the issue completely</li><li>Client only, and the component gets shorter</li></ul> | <ul><li>Some wrong samples are named before the click, others only after it and without a name</li><li>Two reverse files in one sample get the message about a missing forward file, not about the repeat</li><li>The same help text is still wrong for Apply Rules in one case</li></ul> |

It could be merged like this.

## Expand: all problems with samples before the click (recommended)

Unknown indicators, repeated indicators and repeated identifiers, for `list`, `paired` and `paired_or_unpaired`, go into the list of problems and disable the button.

| Pros | Cons |
| --- | --- |
| <ul><li>Nothing new is refused. The same tables fail today, after the click</li><li>On 25.1 the error page in both wizards has no button back to the form</li><li>The message can name the samples. Today's message about repeated identifiers names nothing</li><li>The earlier objection is gone: the nearby branch left this out because the grouping would have been needed twice</li></ul> | <ul><li>A table of pairs shows the message about repeats until the pair indicator is chosen</li><li>`fetch_import_failures_26_2` adds a way back from the error page, so the gain is smaller there</li><li>One more message to merge with `rule_builder_empty_identifiers_25_1`</li></ul> |

<details><summary>What to add, and where</summary>

- **`RuleBuilder/pairedFiles.ts`:** `describeMismatches` also reports samples with an unknown indicator, with the value and the allowed ones, and takes the type of pair, so that it serves `paired` too. For `paired`, a lone file stays allowed.
- **`RuleBuilder/rowGroups.ts`:** a function that names repeated identifiers in any group, with the list they are in. `nameSamples` and its limit of five move here, as both use them.
- **One message per sample:** unknown indicator first, then repeated, then files that don't fit. This also settles the Codex finding about two reverse files.
- **`RuleCollectionBuilder.vue`:** `pairMismatches` becomes one computed list of all these problems. **Only compute it if an identifier column is chosen.** Without one, `rowGroups` has no identifier column, and every row would count as repeated.
- **Then remove** the two error returns in `buildRequestElements`. They can't be reached any more.
- **Wording for a plain list:** add a hint such as "If these files are pairs, add a paired-end indicator."
- **Apply Rules stays unchecked** in the form, as now.
- **Tests:** change the three Jest cases that read the error page to read the list of problems. Add a repeated identifier in a plain list, and no message before an identifier is chosen. No new browser test.

</details>

## Expand: Apply Rules without a list around the pair (recommended, second)

If rules give a single `paired_or_unpaired` collection with one forward file, `DatasetCollectionManager._build_elements_from_rule_data` keeps the name `forward`, and the collection is stored empty. It should rename the file at the top level too.

| Pros | Cons |
| --- | --- |
| <ul><li>The same lost file, the same help text, and the form already does it right</li><li>Not a new check: nothing is refused, and lists already work</li><li>No other branch here changes this function</li></ul> | <ul><li>The branch is no longer client only</li><li>Rare: one sample, no list</li></ul> |

Keep it in its own commit, so that it's easy to take out.

<details><summary>What was run</summary>

Galaxy's own collection manager from this worktree, without a server: a list with one dataset `1`, and rules that use its identifier as the optional pair indicator. The rules gave `forward`, and the stored collection had no elements.

**What to add:** `update_unpaired_identifiers` looks only inside nested collections. Apply the same renaming to the top level if the type is exactly `paired_or_unpaired`. One case next to `EXAMPLE_CREATE_PAIRED_OR_UNPAIRED_COLLECTION`, or a unit test of the manager, is enough.

</details>

## Expand: lists of pairs on the data landing page

`fetchModels.ts` looks for the pair column under the wrong number, so a list of pairs ends in "Error processing table".

| Pros | Cons |
| --- | --- |
| <ul><li>Two lines</li><li>25.1 to 26.2 have it</li></ul> | <ul><li>Another form, with no code in common</li><li>Already fixed on `dev` by [#25489](https://github.com/galaxyproject/galaxy/pull/25489), so it needs a backport, not a second fix</li></ul> |

Not recommended here. Backport those two lines on their own.

## Decided already, subject to John's word

| Scope | Why it stays out |
| --- | --- |
| A check on the server | It changes what the API accepts, so it's planned for `dev`. Until then, a lone reverse file is still lost through the API and in Apply Rules |
| Galaxy's own workbook for these lists | In the workbook parser, with a row of its own |
| Storing collections in batches | Another part of Galaxy, with a row of its own |
| A lone reverse file becomes `unpaired` | More likely a missing file or a wrong row, so it's refused |

## Follow-ups

- **The rules in the list wizard ignore the checkbox for hiding the original datasets.** The form sends `hideSourceItems`, but `ListWizard.vue` reads `hide_source_items`, so the originals are always hidden. Read only, same code on `dev`. It fits a small fix of its own, as it isn't about pairs.
- **Apply Rules keeps only the last file if an identifier is repeated.** Read only. It belongs with the server check on `dev`.

## Contract: only the fix

Leave out the refactorings (2, 3) and the two small fixes (4, 5).

| Pros | Cons |
| --- | --- |
| <ul><li>A smaller diff</li></ul> | <ul><li>The pairing would need a second grouping that must agree with the first. An earlier version had that, and they disagreed in one case</li><li>Without 4 and 5, the button can stay enabled and the new messages can stay hidden</li></ul> |

Not recommended.

## Overlap with open branches

- **`rule_builder_empty_identifiers_25_1`:** keep the two apart. Its own evaluation says to add nothing more there. A trial merge conflicts in five places, all in the same checks, plus `mappedColumnsExist`, which ends up in the file twice. The first expansion touches one of these places again, and I expect no new one. Whichever lands second should keep that branch's rule statuses, and not report an empty identifier a second time as repeated.
- **`fetch_import_failures_26_2`:** no reason to change the scope. In this component a trial merge conflicts in one line, the alert. Both branches are useful on 26.2: this one avoids the error page, that one adds a way back from it.

## What was checked

**Read:** the diff, all debriefs, the prepared issue, and the records and diffs of both nearby branches. **Ran:** the Apply Rules case above and the two trial merges. **Not run:** tests, a server or a browser. The sizes of the expansions are estimates.

The debriefs say that the import wizard closes itself after the click. In the code of 25.1 I found nothing that closes it on the import page. The missing way back is enough reason for the first expansion.
