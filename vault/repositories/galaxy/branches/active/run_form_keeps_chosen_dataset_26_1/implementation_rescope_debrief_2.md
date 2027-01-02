# Second re-scope: landing requests in the API's format

The second scope evaluation ([scope_evaluation.md](earlier_drafts/2/scope_evaluation.md)) found one gap in what the branch promises. It is closed. The version before is [`..._alt_values_requests_only`](alts/values_requests_only.md).

## The gap

A landing request can name a dataset in two ways: as `{"values": [{"src": "hda", "id": "..."}]}`, the format of the form, or as `{"src": "hda", "id": "..."}`, the format of the API. The form only understood the first.

| Version | Shown | Submitted after the history changed |
| --- | --- | --- |
| `release_26.1` | the field fails with an error | the requested dataset |
| This branch, before | the newest dataset, no message | the newest dataset |
| This branch, now | the requested dataset | the requested dataset |

## Added

- **Landing requests** that name an item or a list of items directly are put into the form's format, as reruns already were. Data from a URL is left as it is.
- **Library datasets** stay usable. They don't belong to a history, so the lookup can't find them. The field calls them "Library dataset", as the form doesn't know their name. A collection input refuses them with a message.
- **Empty entries** in a request (`[]`, `[null]`) start the input empty.
- Eight unit test cases. The browser test of the landing page uses the API's format now.

Review: [subagents/rescope_review_2.md](subagents/rescope_review_2.md).

## Hardening after this change

It is about 50 lines with tests, so the steps looked at the change and not at the whole branch again: a review of correctness, tests, structure and speed in one, Codex, and a third scope evaluation. The browser tests and the browser check of the issue's table ran on the final code.
