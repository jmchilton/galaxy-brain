The one new browser test needed no more changes.

Run via Opus 5.6 at medium effort.

`test_upload_activity_warns_about_pairs_that_do_not_match` was polished in [the first round](earlier_drafts/1/polish_e2e_tests_debrief.md). I read it again but did not run it.

- **Selectors:** all come from `navigation.yml` or existing helpers.
- **Waits:** there are no sleeps.
- **Screenshots:** one with the warning and one after sorting.
- **Names of the pairs:** the test checks `S1` and `S2`. Names from a Galaxy download are covered by the client tests.
- **Builder for a single pair:** it has no browser test, on purpose. A component test covers its warning.
