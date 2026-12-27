Run via Claude Opus 5.6 at high effort.

- [x] What does the user see when it fails? Nothing new: the branch adds no requests or error messages, and existing ones are unchanged.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes. They look for roles, names and labels, and run the real chart library and form fields.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes, in the first commit, `6e74c14cf11`.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None. Only labels, button tooltips, spacing and card focus change in the editor and the workflow list.
- [x] Who hits this in practice and what is the evidence? Keyboard and screen reader users: the component stories, which are in a later branch, failed 124 accessibility checks and raised 7 console warnings.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: keeping cards and history items as buttons is simpler, but a button can't contain their other controls.
