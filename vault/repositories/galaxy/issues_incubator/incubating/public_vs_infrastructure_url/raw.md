# Raw idea

From John while reviewing [#25178](https://github.com/galaxyproject/galaxy/pull/25178) (2026-12-02):

> Prefer access url for all user facing things falling back to request.hostname. Use infrastructure_url for internal stuff and fallback to the socket.blah or whatever? Deprecate config.hostname and split it into user_facing_hostname and infrastructure_facing_hostname?

Triggered by #25178 and #25171 adding `public_galaxy_url(config) = instance_access_url or galaxy_infrastructure_url` as the email URL fallback, while request-driven code already uses `url_builder("/", qualified=True)`.

Name mapping: "request.hostname" → `trans.url_builder("/", qualified=True)` (full base URL incl. scheme, port, `galaxy_url_prefix`); "socket.blah" → `socket.getfqdn()`.
