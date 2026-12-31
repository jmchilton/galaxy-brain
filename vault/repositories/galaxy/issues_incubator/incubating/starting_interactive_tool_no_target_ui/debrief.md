# Debrief

Recommendation: post, assigned to John. Prepared 2026-12-31 against `dev` `83f14d24a3d`.

## Reproduced

- In a browser, from [`raw.md`](raw.md), not rerun here: View on a starting tool's dataset, and the starting tool's page.
- In component tests, with [`repro.test.js`](repro.test.js) (throwaway; ran from `client/src/components/InteractiveTools/` in a scratch copy of `dev`): both of those, plus the tool stopped while its page is open. Raw knew that last one only from reading the code.

## What changed from the raw draft

- Raw says the page calls `window.open(null, ...)`. The value is `undefined`; it only reads back as `null` through JSON. Hence a blank tab.
- The "also seen, probably fine" notes were left out. The SSE one is [`sse_entry_points_stale_after_stop`](../sse_entry_points_stale_after_stop/index.md).

## Not verified

- Stopping a tool with its page open, in a browser. The component test removed it from the list instead.
- Real containers.
- `release_25.0` to `release_26.2`: same code, not run.

## Overlap

#21320 (open) is the closest. It is about the tool's own address failing with "Proxy target missing" once Galaxy gives out a link; this is about Galaxy's interface before there is a link. A fix for either leaves the other. No duplicate or open fix was found.

## Review

One round. It corrected the descriptions of #21320 and of the launch card, fixed a contradiction in the alternatives, and stated the limits of the evidence for the stop case.
