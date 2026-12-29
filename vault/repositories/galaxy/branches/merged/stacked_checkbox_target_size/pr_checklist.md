Run via claude-opus-5-6 at high effort.

- [x] What does the user see when it fails? Nothing breaks: a browser without the CSS `lh` unit shows run form help about 2px higher than its switch.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A. No tests added; happy-dom computes no layout, so a unit test could only repeat the CSS.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Checkbox, radio and boolean inputs in the run form get slightly taller rows.
- [x] Who hits this in practice and what is the evidence? Anyone using stacked options, such as tool form lists or export settings; found with axe in Chromium, not from a user report.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes. A gap in the export options leaves other stacks failing; one in the groups misses hand-written columns.
