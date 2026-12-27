Subagent run via claude-fable-5-2. Codex ran as `gpt-6.3-astra`, reasoning effort `none`, read-only sandbox, with the diff on stdin.

# Review of the re-scope commit

Two independent reviews read the first version of the re-scope commit (`5f4790e5b3b`, not pushed): a review subagent and Codex. Both found the same flaw in how that version avoided a second refresh, and the subagent found a second one. I replaced the mechanism with a simpler one, which removes both, and reworded the comment and two names they flagged. The commit as pushed, `543629be80a`, is the reworked one.

The first version kept, per revision, a note that a request from the page was unanswered, and held back the status trigger while it was. The reworked version has no such note. The status trigger fires as it did before the re-scope. After a successful answer the page refreshes the tools and reads the status once, and that one read is not taken as a change.

## Acted on

- **Two overlapping requests for one revision shared one note** (both reviews). Install, see Installed, click Uninstall, and have both requests fail: the tools were never refreshed, where the branch before the re-scope refreshed them. Gone with the note.
- **A request that is never answered held back the status trigger for good** (subagent). Gone with the note. A unit test now covers "status shows Installed while the request is unanswered".
- **The comment on the status read did not say it is what prevents the second refresh** (subagent). Reworded.
- **`isShown` and `changeToolbox`** (subagent). Now `isMounted` and `requestToolboxChange`.

## Not acted on

- **An older poll answered late can roll the shown status back, and the next poll then refreshes again** (both reviews). The same rollback caused a second refresh before the re-scope, it needs answers out of order, and it costs one extra reload.
- **A refresh on any successful answer**, including Reset of a failed installation and an install that reports nothing was installed (subagent). One unneeded reload each; telling them apart would mean reading the answer's body.
- **The two closed-details tests wait with one `flushPromises()`** (subagent). If that were too short they would fail, not pass wrongly. No failure in repeated runs.

## What the reworked version costs

An open tool panel reloads twice when a poll sees the final status before the request is answered. That happens when dependency repositories are installed after the watched one, where the second reload is the one that picks them up, or when a poll lands in the moment between the status being stored and the answer arriving.

<details>
<summary>Details</summary>

### Codex

1. P1, `Index.vue`: a second action on the same revision can erase a pending toolbox change. "requestsInFlight stores one Boolean per revision. Polling removes the busy state when the expected status arrives, allowing another action before the first HTTP request settles. The second action overwrites the first action's recorded change with false, and either request's finally block can delete the other's entry." Confirmed by reading.
2. P2, `Index.vue`: an older poll can cause a second refresh after a successful request. "A periodic GET captures Cloning but its response is delayed. The POST succeeds, refreshTools runs, and the immediate GET returns Installed. The delayed GET then returns Cloning. The next periodic GET reports Installed again." Correct, and not new: see above.

Coverage note from Codex: it reviewed the supplied diff and context only and ran nothing.

### Subagent

Findings 1 to 4 are summarised above. It also checked and found fine:

- After unmount the refresh only drops the caches and requests nothing.
- Entries for different revisions of one repository are independent.
- After a failed request the status trigger resumes.
- The server installs and uninstalls inside the request handlers.
- Two invalidations in quick succession yield one fresh result in the store, and `ToolPanel` reloads once per drop.
- Error display, the dialog closing only on success, the busy state and Reset's wait states are unchanged.
- Each new test fails without the code it covers (by reading; I confirmed it by mutation on the reworked version).

It ran the details unit test file three times (13 tests passed each time) and nothing else.

### Mutations run on the reworked version

Each of these makes at least one test in `Index.test.ts` fail:

| Mutation | Failing tests |
| --- | --- |
| No refresh when the request is answered | 7 |
| The status read after an answer counts as a change | 1 |
| No status read after an answer | 1 |
| Panel sections fetched after the details were closed | 1 |
| No status trigger | 2 |

</details>
