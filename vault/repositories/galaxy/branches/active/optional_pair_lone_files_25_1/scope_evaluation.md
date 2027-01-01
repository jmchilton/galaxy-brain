Run via Claude Opus 5.6 at high effort.

# Scope evaluation, second round

**Recommendation: keep the scope as implemented.** The branch fixes everything the form does wrong with files that lack a partner, and reports related mistakes in the same place before the click. It also closes the one gap in Apply Rules that takes no new check. I looked for another expansion, and what's left is either decided already or a different bug. No commit should go either: the fix needs the first five, and the two added later complete it. It's the right size for `release_25.1`, because nothing is refused that gave a correct collection before, and the API accepts what it did.

Reviewed: `41ee2dc2dd0..2f58cbad4b3`, 8 commits. A quality review later moved code between the commits and added one, without changing what the branch does. So most commit numbers here are out of date; the titles aren't. The [first round](earlier_drafts/1/scope_evaluation.md) recommended two additions, and both are in.

## Possible Decompositions

The branch adds 623 lines and removes 162. About 210 of the added lines are code and help text, the rest tests. In landing order:

| | Commit | Lines (+/-) | Needs |
| --- | --- | --- | --- |
| 1 | `628ffaa56bf` Baseline tests | 214 / 0 | – |
| 2 | `b763a853fb2` Refactoring: indicators in one place | 37 / 16 | 1 |
| 3 | `ae65b664f32` Refactoring: group the rows first | 95 / 111 | 2 |
| 4 | `9a04dbe23d5` A failed rule disables the button | 18 / 8 | 1 for its test |
| 5 | `d8f817dbecb` The list of problems stays visible | 1 / 1 | – |
| 6 | `78e9c68a058` The fix | 205 / 40 | 2 to 5 |
| 7 | `e67e0d31855` Wrong identifiers are reported before the click | 114 / 78 | 6 |
| 8 | `2f58cbad4b3` Apply Rules without a list | 42 / 11 | – |

- **One PR,** reviewed by commit.
- **Two PRs:** 1 to 7 (the form), and 8 (the server). They share no code and can land in any order.
- **Three PRs:** 1 to 5 (refactorings and the form's own checks), then 6 and 7 (the files), and 8 at any time.

## As implemented (recommended)

A lone forward file becomes `unpaired`, from links, history datasets and in Apply Rules. Samples that don't fit together, unknown or repeated indicators, repeated identifiers and missing columns are named before the click.

| Pros | Cons |
| --- | --- |
| <ul><li>Covers all routes into the form, at any list depth</li><li>All identifier mistakes show in one place, while they can still be corrected</li><li>The component gets about 90 lines shorter</li><li>The server change is small and refuses nothing</li></ul> | <ul><li>Lone reverse files are still lost without a message in Apply Rules and through the API, until the server check on `dev`</li><li>The code that builds the request is rewritten on a release branch. 600 random tables gave the same requests as before, apart from the intended changes</li><li>Overlaps with `rule_builder_empty_identifiers_25_1`</li></ul> |

## Expand: the checkbox for hiding the original datasets

In the list wizard, the rule builder's "Hide original elements" has no effect, and the originals are always hidden. The form sends `hideSourceItems`, but `ListWizard.vue` reads `hide_source_items`.

| Pros | Cons |
| --- | --- |
| <ul><li>About two lines</li><li>It's on the route from history datasets that this branch repairs</li></ul> | <ul><li>It has nothing to do with pairs, and affects every list made there with rules</li><li>In a file the branch doesn't touch, and it can land alone at any time</li><li>Needs its own test and its own line in the PR</li></ul> |

Worth fixing on 25.1, but in a small PR of its own. I only read the code. It's the same on `dev`.

## Contract: without Apply Rules

Drop `2f58cbad4b3`.

| Pros | Cons |
| --- | --- |
| <ul><li>Client only, apart from the help text</li></ul> | <ul><li>The help text, which both share, stays wrong for a single collection in Apply Rules, and the file is lost</li></ul> |

Not recommended. It's still the easiest commit to take out if a reviewer objects.

## Contract: only problems with optional pairs before the click

Drop `e67e0d31855` and `2f58cbad4b3`. That is the [original scope](alts/original_scope.md).

| Pros | Cons |
| --- | --- |
| <ul><li>Smaller, and closer to the issue</li><li>Plain lists and normal pairs keep their old messages</li></ul> | <ul><li>Some wrong samples are named before the click, others only on an error page without a way back</li><li>Two checks of the same groups, in two places</li></ul> |

Not recommended. The check for missing columns belongs to this commit: without it, every row would count as repeated if the identifier column doesn't exist.

## Contract: leave the shared parts to the other branch

Drop `9a04dbe23d5` and the check for missing columns, because `rule_builder_empty_identifiers_25_1` has both.

| Pros | Cons |
| --- | --- |
| <ul><li>Fewer conflicts between the two</li></ul> | <ul><li>That branch is waiting for a decision, and this one would have to wait for it</li><li>Without them, the new checks can judge a table whose rules failed</li></ul> |

Not recommended. If that branch lands first, drop them in the rebase.

## Decided already, subject to John's word

| Scope | Why it stays out |
| --- | --- |
| A check on the server | It changes what the API accepts, so it's planned for `dev`. It should also cover a forward and an unpaired file together in Apply Rules, which Codex found |
| Galaxy's own workbook for these lists | In the workbook parser, with a row of its own |
| Storing collections in batches | Another part of Galaxy, with a row of its own |
| A lone reverse file becomes `unpaired` | More likely a missing file or a wrong row, so it's refused |

**Known and left out:**

- **Lists of pairs on the data landing page** need a backport of [#25489](https://github.com/galaxyproject/galaxy/pull/25489).
- **Negative column numbers** can only be typed by hand, and fail as before.

## Merging

- **26.0 and 26.1** merge cleanly, 26.2 has one small conflict and `dev` two, in the imports and the alert.
- **`rule_builder_empty_identifiers_25_1`** conflicts in four places, and `mappedColumnsExist` ends up in the file twice. Keep the two branches apart. Whichever lands second should report an empty identifier only once.
- **`fetch_import_failures_26_2`** has one conflict in this component. It's no reason to change the scope.

## What was checked

**Read:** the diff, the debriefs and reviews of both rounds, the prepared issue, the routes into the form, and the last scope evaluation of the nearby branch. **Ran:** the trial merges. **Not run:** tests, a server or a browser. The comparison of 600 tables is from the [review of the expansion](subagents/rescope_review_1.md).
