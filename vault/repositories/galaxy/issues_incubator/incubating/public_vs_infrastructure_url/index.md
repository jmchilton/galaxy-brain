# Separate user-facing and infrastructure Galaxy URLs

Emails, notifications, RO-Crate exports and agent/MCP responses build links from `galaxy_infrastructure_url`; proposes request URL → `instance_access_url` → `galaxy_infrastructure_url` (with startup warning) for user-facing, and a user-facing replacement for `config.hostname`. **Recommendation:** post for 27.0 after John settles request-vs-access precedence; follow-up to [#25171](https://github.com/galaxyproject/galaxy/pull/25171) and [#25178](https://github.com/galaxyproject/galaxy/pull/25178).
