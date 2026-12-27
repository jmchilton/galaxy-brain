Run via claude-fable-5-2 at medium effort.

- [x] What does the user see when it fails? A probe that is rejected, not OK or not JSON opens the public GTN with a "Click to run unavailable." link to the admin docs; a probe that never settles shows nothing, as before.
- [x] Is the diff free of unrelated or stale generated changes? Yes!
- [x] Are unit tests not just testing the literal implementation? N/A - no unit tests; the three browser tests assert what the user gets (frame address, the "unavailable" link, the tool form), not how the probe works.
- [x] Are baseline tests in their own leading commits (if applicable)? Yes - `c67184a3031` leads, leaves the webhook alone and holds the proxied test plus the helper refactor; its stub already answers `api/swagger.json`, which the base webhook never requests.
- [x] Are the comments free of excess archeology? Yes.
- [x] If comments contain some description of previous implementation, bugs, etc.. - what purpose do they serve? N/A
