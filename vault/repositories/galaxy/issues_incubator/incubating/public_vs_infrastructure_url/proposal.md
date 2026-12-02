Links and hostnames that users see are built from `galaxy_infrastructure_url`, the address jobs and containers use to reach Galaxy, so they can point at an internal host or at the `http://localhost:8080` default.

| Where (`dev`) | What users see | Comes from |
|---|---|---|
| `managers/run_notifications.py:317` | links in tool and workflow completion notifications and emails | `galaxy_infrastructure_url` |
| `managers/notification.py:339` | storage operation run link | `galaxy_infrastructure_url` |
| `workflow/completion_hooks/export.py:123` | Galaxy URL in exported RO-Crate metadata | `galaxy_infrastructure_url` |
| `webapps/galaxy/api/mcp.py:235` | URLs returned to MCP clients when no HTTP request is available | `galaxy_infrastructure_url` |
| `agents/operations.py:212,904` | server URL and dataset download URL returned to agents | `getattr(config, "galaxy_infrastructure_url", "http://localhost:8080")` |
| `config.hostname` → default `email_from` | sender `galaxy-no-reply@<host>` | host of `galaxy_infrastructure_url` if set explicitly, else `socket.getfqdn()` |
| `job_execution/actions/post.py:62,64` (25.1 `EmailAction`) | links in job completion emails | `galaxy_infrastructure_url` |

Code that runs inside a request already gets this right: message and sharing notifications (`services/notifications.py`, `services/sharable.py`), password reset (`managers/users.py`), and invocation and model store exports (`trans.request.url_path`) use the request's own URL, and `mcp.py` prefers the request too. `instance_access_url` ("URL used to access this Galaxy server. Used outside of web contexts") exists for the rest, but only the `instance_access_link` Markdown directive reads it. `config.hostname` is not a config option; it is derived at startup and its only reader is the default `email_from`.

The schema describes `galaxy_infrastructure_url` as the URL "as accessible within your local network", used by Pulsar and Interactive Tool containers. A server that sets it to an internal address for those, as it should, sends users emails that link to that address.

## Context

A follow-up to 🔀 #25171 and 🔀 #25178, which add `public_galaxy_url(config)`: `instance_access_url`, falling back to `galaxy_infrastructure_url`. That fixes the order for notifications but skips the request URL and leaves the other call sites alone.

## Proposed Approach

One rule. A user-facing URL is the URL of the request that started the work; failing that, `instance_access_url`; only then `galaxy_infrastructure_url`, which is right on single-host and development servers but not where it names an internal address. Internal URLs stay on `galaxy_infrastructure_url`, unchanged.

<details><summary>Approach in detail</summary>

- **One helper.** `public_galaxy_url(config, trans=None)`: `trans.url_builder("/", qualified=True)` when there is a request, else `config.instance_access_url`, else `config.galaxy_infrastructure_url`. Use it in the notification and sharing services (replacing their copies of that expression), `mcp.py`, `agents/operations.py` and the RO-Crate export.
- **Capture the request URL for deferred work.** Tool runs, workflow invocations and storage operations are requested inside a request but notified from a job handler or Celery task. Add a nullable `galaxy_url` column to `run_notification_request` (set in `tools/execute.py` and `WorkflowInvocation`'s notification request) and to the storage operation run, and use it before `instance_access_url`. Model stores and invocation exports already carry `galaxy_url` this way.
- **Replace `config.hostname` with a user-facing hostname.** Host of `instance_access_url`, else host of an explicitly set `galaxy_infrastructure_url` (keeps today's sender domain for servers that only set that), else `socket.getfqdn()`. Use it for the default `email_from` and for the notification greeting when no URL is known (today that falls back to `server_name`, e.g. `main`). Release note: the default sender domain changes where `instance_access_url` and `galaxy_infrastructure_url` name different hosts and `email_from` is unset.
- **Say so at startup.** Warn when email or notifications are enabled, `instance_access_url` is unset, and `galaxy_infrastructure_url` will be used for links users see.
- **Docs.** `instance_access_url`: the public URL used in emails, notifications and exports. `galaxy_infrastructure_url`: used for those only when `instance_access_url` is unset and there is no request URL.

</details>

## Alternative Approaches

Preferring `instance_access_url` over the request is simpler but sends users on a second domain or subdomain of the same server to the canonical host, which #25171 set out to avoid. Splitting `config.hostname` into user-facing and infrastructure-facing attributes adds an attribute nothing would read: internal code uses the full `galaxy_infrastructure_url`, never its host.

<details><summary>Alternatives In Detail</summary>

### Alternative: `instance_access_url` first, request URL as fallback

<details><summary>Description</summary>

#### Details

Every user-facing link uses `instance_access_url` when set, so all links are canonical regardless of the origin the user came from.

#### Why the proposed approach is preferred

It inverts the convention request-driven code already follows (`url_builder(..., qualified=True)`, `mcp.py`'s request-first builder) and drops users on branded or secondary domains onto the main host. Its one advantage is behind a proxy that does not forward the host, where the request URL can itself be internal; that is a proxy misconfiguration other request-built links (password reset, sharing) already depend on.

</details>

### Alternative: split `config.hostname` into `user_facing_hostname` and `infrastructure_facing_hostname`

<details><summary>Description</summary>

#### Details

Deprecate `hostname` and derive two hostnames, one from each URL.

#### Why the proposed approach is preferred

`hostname`'s only reader is the default `email_from`, which is user-facing. Pulsar, job runners and Interactive Tools need the full `galaxy_infrastructure_url`, so an infrastructure hostname would have no consumer.

</details>

### Alternative: config only, without the request URL (#25171 as is)

<details><summary>Description</summary>

#### Details

`public_galaxy_url()` returns `instance_access_url or galaxy_infrastructure_url` everywhere, request or not.

#### Why the proposed approach is preferred

It reaches for the infrastructure URL even when the request that started the work said exactly where the user is, so a server without `instance_access_url` emails internal links it could have avoided.

</details>

### Alternative: never use `galaxy_infrastructure_url` for user-facing links

<details><summary>Description</summary>

#### Details

When neither a request URL nor `instance_access_url` is known, leave links out.

#### Why the proposed approach is preferred

On single-host and development servers the infrastructure URL is the public URL, and dropping links there loses working links to guard against a misconfiguration the startup warning already reports.

</details>

### Alternative: make `hostname` a configuration option

<details><summary>Description</summary>

#### Details

Let admins set the hostname directly.

#### Why the proposed approach is preferred

A third overlapping setting next to `instance_access_url` and `email_from`, both of which already let admins say what users should see.

</details>

</details>
