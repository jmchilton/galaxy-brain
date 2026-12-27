# `gtn_webhook_proxy_probe_26_2_alt_original_scope`

The branch as first extracted from `galaxy_ui_driver`: one commit, `3e8ca7e2c30`, on `release_26.2`. It changes only the probe in `config/plugins/webhooks/gtn/script.js`, from `/training-material/` to `/training-material/api/topics.json` with a JSON content type required.

The working branch differs in four ways:

- It probes `api/swagger.json` instead. `api/topics.json` is only written by production GTN builds, so a local development build would have been treated as unproxied.
- It adds browser tests under `test/integration_selenium`, with the proxied case in a leading "Baseline tests" commit.
- It falls back to the public GTN when the probe request fails, and compares the content type case-insensitively.
- It updates `doc/source/admin/special_topics/gtn.md`.

Pushed to `jmchilton`.
