Run via opus.

# Performance challenges debrief

Head `2bc5b95a342`. **No performance problem found, and nothing to change in the code or tests.** The branch adds no queries and no requests.

## Server

The new code is one loop over the input dictionaries, which are already built. It reads only the first option of each input.

Measured by calling `_unset_repeated_initial_data` directly, with made-up inputs of 50 options each (the server's page size):

| Data inputs | New loop | `json.dumps` of the same inputs | SQL |
| --- | --- | --- | --- |
| 2 | 3 µs | 69 µs | 0 |
| 20 | 9 µs | 680 µs | 0 |
| 200 | 98 µs | 6,755 µs | 0 |

- The response gets 16 bytes smaller per emptied input. The options stay the same.
- History size doesn't matter to the loop (read). The lookups that fill the options are unchanged.
- The server still looks up an initial value for each input and then drops it for repeated ones (read). Skipping that lookup would need the options first, so it isn't worth it here.

## Client

Measured with the real `FormDisplay` and `FormData` in a temporary Vitest file: three inputs, two of them repeated, then five reloads with a new dataset each time. "Filled" is how the form starts without the fix.

| | Filled | Empty |
| --- | --- | --- |
| Requests for more options or a search | 0 | 0 |
| `input` events from the fields, on opening | 3 | 3 |
| `input` events from the fields, per reload | 3 | 3 |
| Form changes (`onChange`), on opening | 4 | 2 |
| Form changes, over five reloads | 0 | 0 |
| Validation events, per reload | 0 | 4 |

- The first form mounted in the file made one other request, which I didn't identify. It came first in either order, filled or empty, and never again.
- **No loop.** On a reload, an empty field sends `null` once. The form sees no change and stops.
- **More validation events.** A form with an empty required input repeats its error about once per input on each reload. Any empty required input already did this. They send no requests.
- **Reloads aren't slower.** With 40 inputs, a reload took 422 ms empty and 615 ms filled, in the test environment. Only the comparison means something.
- If a later reload no longer marks the inputs as repeated, each fills once and stops.

Read, not measured:

- `WorkflowRun.vue` loads the whole run model again whenever the history changes. That was so before, and doesn't depend on the input values.
- In the expanded form, data inputs don't trigger tool form requests (`tools/<id>/build`). Their values go only into the submission.
- The workflow graph only redraws. It fetches nothing when an input changes.

## Seen on the way, not about performance

This is an older problem. If a chosen dataset isn't among the first 50 options after a reload, the form loses the choice. Without the new attribute, it silently switches to the newest dataset. With it, the input becomes empty and **Run** waits, which is safer. Measured in the same Vitest file; not tried in a browser.

## Not done

No server, database, API or browser test was run. No query-count test was added: the new code can't reach the database.
