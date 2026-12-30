# Debrief

Recommendation: post, as `kind/bug`.

## Evidence

- The screenshot is from the failing CI run named in [raw.md](raw.md). It ran a `dev`-based branch whose pair cell, builder and `useAgGrid.ts` match `origin/dev`.
- The measurements were made on `release_26.2` during the Selenium test work and are in [raw.md](raw.md). They were not repeated here.
- Read from code, not tried in a browser: a swapped row looking the same, dragging a column wider, and Back/Next rebuilding the grid. The proposal says so.
- Only the Upload panel was measured. Other side panels are assumed to take the same width.
- The column sizing is the same back to `release_25.0`, where the builder was added. Before #25552 the swap and unpair icons were plain icons rather than buttons, so those releases have slightly more room for text. They were not run.

## Duplicates

None found. #25617 has the same cause (columns fitted without a minimum width) and says this builder was not checked. Its branch gives these columns 125 px, which is too little for a pair.

## Review

One round. It corrected the proposed fix, which needs minimum widths on the identifier columns too, or they get squeezed. It also corrected two pixel estimates and the menu labels in the reproduction steps.

## Seen, not included

In the screenshot the hand-made pair's list identifier is `.fasta`, the names' common ending, although "Remove file extensions?" is on. That is a separate question and was not looked into.
