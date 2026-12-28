# Test challenges review — galaxy#25177

- Profile: gx_test_challenger (`_shared/reviewers/gx_test_challenger.md`)
- Model: Claude Opus 5.5, effort: low
- Reviewed commit: `915d7ef6265e40a8a0d21d2eba16093f519b6e0c`
- Debrief: [test_challenges_debrief.md](test_challenges_debrief.md)

New unit tests run on PR head: 16 passed. Red check (implementation restored from `origin/dev`): every new test fails at its own assertion. Dropping only the reason `.replace()` also fails the 3 tests that cover it. The `url_without_userinfo`, `validate_non_local` and `test_data_fetch` tests are good as they are.

## P2 1 — Legacy upload tool tests belong in the existing upload API tests

`test/unit/app/tools/test_legacy_upload_tool.py` loads `tools/data_source/upload.py` through `importlib`, monkeypatches `sniff.stream_url_to_file` and `get_file_sources`, builds `Bunch` datasets, and fakes the requests `HTTPError` text itself. The test assumes requests quotes the URL instead of checking it. A `pytest.skip` when the tool file is missing can't trigger in a Galaxy checkout, but it could hide the test. The composite test covers the same `fetch_problem` helper again.

Fix: add a userinfo variant of `test_upload_from_404_url` in `lib/galaxy_test/api/test_tools_upload.py`. Serve a 404 from `test_http_server`, put `user:secret@` in the netloc, upload through upload1 with `self._upload(url, assert_ok=False)`, then assert the dataset is in `error` state, `"secret" not in misc_info`, and the shown URL is in `misc_info`. Drop the new unit test file. (Not written or run here.)

## P3 1 — Replace the `MagicMock` `_fetch_util` test with an API fetch test

`test/unit/webapps/galaxy/services/test_fetch_util.py` is a new file with one `MagicMock` trans test, with hand-set `external_chown_script` and `looks_like_uri`, for a one-line message change. The fetch API returns this message directly. Fix: in `test_tools_upload.py`, call `dataset_populator.fetch` with `{"src": "url", "url": "unknown://user:secret@example.org/a.bed"}`. Assert 400, `secret` absent from `err_msg`, and `[unknown://example.org/a.bed]` present. Drop the file. (Not written or run here.)

## P3 2 — Doctest repeats the parametrized test (optional)

`url_without_userinfo`'s doctest repeats two of the cases in `test_url_without_userinfo`. Optional: keep the parametrized test and drop the doctest.
