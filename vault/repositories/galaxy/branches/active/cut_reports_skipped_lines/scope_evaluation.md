**Recommendation: land it as it is.** No other scope is clearly better for users or reviewers.

Run via Opus at high effort.

This is the second evaluation. The [first](earlier_drafts/1/scope_evaluation.md) led to the setting, `chomp` and version 1.0.3. Users now learn that lines are missing, and can get them back. What remains is either a different topic or another tool.

Before the issue is filed, its [proposal](../../../issues_incubator/incubating/cut_drops_hash_lines/proposal.md) needs an update: it still says that the setting can follow separately, and doesn't mention the lost last character.

## Possible Decompositions

The branch adds 88 lines and removes 33. 56 of the added lines are tests. It could be split into three PRs, in this order:

| PR | Commits | Contains | Version |
|---|---|---|---|
| 1. Message | `0ef44c22365`, `b740e89a23e`, `39c0e8af36c` | Baseline test, simpler loop, number of skipped lines, help | 1.0.2 |
| 2. Last character | `1ad036dcb33` | `chomp` and its API test | 1.0.2 |
| 3. Setting | `a65a59f3dad` | Three choices, two tests, safe update for workflows | 1.0.3 |

1 and 2 don't need each other, but touch neighbouring lines. 3 builds on both. The simpler loop could also be a PR of its own, before the others.

## Scopes considered

### 1. As implemented (recommended)

Reports the skipped lines, adds a setting for them with today's behaviour as the default, and keeps the last character of a file without a final line break.

| Pros | Cons |
|---|---|
| <ul><li>Solves the problem, not only its silence</li><li>Existing workflows keep their output, except for the last-character fix</li><li>One new version covers everything</li></ul> | <ul><li>One more question in a form that is used a lot</li><li>Two topics in one PR, so the description must name both</li></ul> |

### 2. Without the setting

The message, the help and `chomp` only. The version could stay at 1.0.2.

| Pros | Cons |
|---|---|
| <ul><li>Smaller, with no change to the form</li><li>Nothing to discuss about choices or versions</li></ul> | <ul><li>Tells users that their column names are gone, but not how to keep them</li><li>A later PR would have to open the same loop again</li></ul> |

If reviewers don't want the setting, its commit can be dropped and the help shortened. It is the last one.

### 3. Without the third choice (`data`)

Only "leave them out" and "keep the `#` at the start of the line".

| Pros | Cons |
|---|---|
| <ul><li>A simpler question: keep the column names or not</li><li>About 15 lines fewer, most of them a test</li></ul> | <ul><li>Values such as `#1F77B4` have no right choice: cutting `c2,c1` moves the `#` to the other column, with no message</li><li>The issue names this case</li></ul> |

This is the closest call. The choice is rarely needed, but it costs one condition in the script, and its label says when to use it. Adding it later would need another version.

### 4. Commas inside quotation marks

Split CSV only at commas outside quotation marks.

| Pros | Cons |
|---|---|
| <ul><li>Stops wrong columns, which come without a message today</li></ul> | <ul><li>Changes output, or needs a second setting</li><li>Needs rules for a lone quotation mark (`5" pipe`), for doubled ones, and for quotation marks in the output</li><li>Converting from `csv` to `tabular` already does it, and the help now says so</li><li>Rare: 1 of the 116 Cut steps in IWC uses Comma</li></ul> |

It is a feature of its own, and nothing in this branch gets in its way.

### 5. A `profile` for the tool

Cut has none, so any text on stderr fails its job. With a recent profile, only the exit code counts.

| Pros | Cons |
|---|---|
| <ul><li>A harmless warning would no longer fail the job</li><li>Many of the other tools in `tools/filters/` have one</li><li>One attribute</li></ul> | <ul><li>Changes when jobs fail, which has nothing to do with lines that start with `#`</li><li>A profile brings other changes too, and each needs a check for this tool</li><li>Users of this branch gain nothing: the message on stdout works without it</li></ul> |

A good small follow-up.

### 6. The same message for Merge Columns

Merge Columns (`mergeCols1`) also leaves out lines that start with `#` without saying so.

| Pros | Cons |
|---|---|
| <ul><li>The same problem, and a few lines to fix</li><li>Tools that behave alike would say so alike</li></ul> | <ul><li>Another tool and another script, with no shared code</li><li>It leaves out empty lines too, and already has a message about "invalid lines", so the wording needs its own thought</li><li>It would soon need the same setting</li></ul> |

The coordinator ruled other tools out of this branch. Follow-up only, once reviewers have agreed on the wording for Cut.
