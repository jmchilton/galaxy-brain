Run via Claude Opus 5.6 at high effort.

# Polish E2E tests debrief, third round

I read the four browser tests for sample sheets again, and there is nothing to change.

They are the same as at the end of the [second round](earlier_drafts/2/polish_e2e_tests_debrief.md).

- **Selectors** are all in `navigation.yml`, there are no sleeps, and each test takes a screenshot.
- **Pairing names that are nearly the same:** the files in these tests, and in those for the list builders, have exact partners. None of them needs the step that was removed. I checked this by reading.

The browser tests were not run in this step.
