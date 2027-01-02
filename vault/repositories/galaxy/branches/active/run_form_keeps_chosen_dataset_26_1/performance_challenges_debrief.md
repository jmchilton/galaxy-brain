Run via Claude Opus 5.6.

# Performance challenges debrief

**The one real problem is gone:** the new "Loading more" line, which made tool forms send more requests too, was taken out again. Reviewed at `b408b549cc9`; the numbers below are for that version.

What was done instead, and what was taken over:

- **Loading pages:** `FormData` is as before. The loader of the workflow inputs (`historyOptions.ts`) reads on until half a page fits, and at most 10 pages for one scroll or search. So the number of requests is limited, and tool forms aren't touched. The cost: after 10 pages with hardly anything that fits, the list has to be opened again or scrolled to go on.
- **Slow loop in `chosenItems.ts`:** taken over.
- **Tool steps:** they skip the lookup if a newer update has started, and take over the paging state. Both taken over.

## Problem: "Loading more" asks again after every answer

Every answer renders a new line, and the observer fires again if that line is in view. That is right when a page adds nothing. It also happens in three cases where it shouldn't:

- **After a full page.** The list grows a moment later than the line is replaced, because a worker filters the options. So the line can still be in view.
- **Beyond 1000 options.** Both kinds of list show at most 1000, so the line never leaves the view and the form reads on to the end of the history.
- **After a search.** The answer to an earlier page and the answer to the search each ask for the next page. From then on, two rows of requests run side by side.

Requests sent by the built `FormData` in headless Chromium. The server was simulated and answered after 100 ms. One run each, on a busy machine:

| Case | One line, as before | Branch | Proposed |
| --- | --- | --- | --- |
| Scroll to the end once, 500 loaded | 1 | 2 | 1 |
| Scroll to the end once, 1000 loaded, 4 s | 1 | 9 | 1 |
| Column select, the same with 1050 loaded | 1 | 32 | 1 |
| Nothing fits, 5000 items, list left open | 1 | 99 | 26 |
| Nothing fits, six searches: requests per second | 0 | 19 | 9 |
| Column select, nothing fits, not touched, 3.5 s | 1 | 32 | 28 |

"As before" keeps one line, like the release. It doesn't find items further back, which is why the branch changed it.

- **List closed:** the dropdown stops. None of the runs sent a request after closing. The column select has no closed state, so it reads on while it is on the screen.
- **Never ending:** no. It stops at the end of the history, or when a request fails. But each history change starts it from the first page again.
- **Tool forms:** the first two cases affect them. Pages without any fitting items hardly do, as the server usually fills each page. A later page of collections costs the server more, because it filters all earlier ones again.

### Proposed

1. `FormData.vue`: render a new line only if a page added fewer than 25 options, and only for the answer to the latest request. With a test that fails on the branch.
2. `FormData.vue`: after such a short page, ask for 100 and then 200 items. Searches stay at 50.

**Left open:** a column select for several collections still reads the whole history if little fits, again after each change. Filtering by collection type on the server would solve it. A limit on pages in a row would be simpler, but could hide items that fit.

## Slow loop in `chosenItems.ts`

For each chosen item, `toPinnedOption` searches all options of the input. In tool steps those include the chosen items. Time of one lookup without the network, median of 5:

| Chosen in a tool step | Branch | Proposed |
| --- | --- | --- |
| 500 | 33 ms | 4 ms |
| 1000 | 120 ms | 8 ms |
| 2000 | 420 ms | 19 ms |

Workflow inputs are fine: 13 ms for 1000. The proposed edit builds a set once per input.

## Requests for the chosen items

Counted in Vitest for a workflow with one input:

| Event | Requests |
| --- | --- |
| Open the form | 1 run form |
| History change, choice on the first page | 1 run form |
| History change, choice further back | 1 run form and 1 lookup |
| Switch from simple to expanded and back | 0 |

- A lookup is one request per 100 items. A switch needs one only for items that were chosen from a later page since the last change.
- Each tool step of the expanded form sends its own request per change, as before, and its own lookup if needed.
- A search is one request, plus the pages described above.

Two small edits in `WorkflowRunDefaultStep.vue`:

- Skip the lookup if a newer update has started.
- Take over `options_meta` on an update. Without it, scrolling goes on from the old position and leaves a gap. That was so before the branch. Found by reading, not reproduced.

## Fine as it is

- `historyOptions.ts`: adding a page of 50 to 5000 loaded options takes 3 to 4 ms, to 20,000 about 11 ms.
- `FormData` with its select, for one more page on 5000 loaded options: 454 ms with 300 chosen (release: 450) and 1.2 s with 1000 (release: 1.5). With one chosen it is 191 ms against 125 in a single run. jsdom, filter workers mocked.

The server side of the lookup didn't change. Its numbers are in the [earlier debrief](earlier_drafts/1/performance_challenges_debrief.md) and weren't measured again.

## Checks

With all edits, the tests of `FormData`, `chosenItems` and `WorkflowRunDefaultStep` pass. `vue-tsc` and the browser tests weren't run. No real server was used.
