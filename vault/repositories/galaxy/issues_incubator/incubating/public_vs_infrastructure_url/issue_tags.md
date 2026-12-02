- `kind/enhancement` — user-facing URL handling across emails, notifications, exports and agents
- `area/configuration` — `instance_access_url`, `galaxy_infrastructure_url` and derived `hostname`/`email_from`

Milestone: 27.0 (needs a migration). Dropping the infrastructure fallback from #25171's `public_galaxy_url()` can land in 26.2 separately.
