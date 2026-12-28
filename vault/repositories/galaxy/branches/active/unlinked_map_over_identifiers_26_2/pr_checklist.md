Run via Claude Opus 5.6 at high effort.

- [ ] What does the user see when it fails? Nothing, if a collection is combined with a batch of datasets and either is unlinked: one job per collection element runs, all with the first dataset, and the request succeeds; most nested requests with unlinked datasets gave an error before.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? Yes, they check the inputs and order of the resulting jobs, and the API test checks the contents under each identifier.
- [x] Are baseline tests in their own leading commits (if applicable)? N/A
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
- [x] Which existing workflows change behavior (if any)? None: workflow steps only map over linked collections, and "Unlinked" in the run form starts separate invocations through code this doesn't touch.
- [x] Who hits this in practice and what is the evidence? Only API clients that send `linked: false` for a tool, as the tool form never does; reproduced through the API, but no user report found.
- [x] Were simpler or existing approaches considered? If yes, describe which and why they weren't pursued. If no, why not? Yes: running all unlinked inputs outermost is simpler, but would mislabel an unlinked list with linked datasets, which was right before.
