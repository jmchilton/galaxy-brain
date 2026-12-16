# Review of galaxyproject/galaxy#25347

- Profile: default
- Model: Claude Opus 5.5
- Effort: medium
- Reviewed commit: 74f698a401d878f078301cb05db8545d2374d501 (base `release_26.2`)

## Verdict

Request changes. The override is correct for the backends that get it (`oidc`, `keycloak`, `cilogon`, `auth0`), but the providers the PR names, Life Science and a CAS-based IdP, don't inherit from `GalaxyOpenIdConnect`. With their dedicated providers, the bug is still there. The fix is small: move the two methods to a mixin and apply it to the other backends.

## Findings

### P1 1: `lifescience`, `cesid` and eight other providers still refresh with the old method

`BACKENDS` in `lib/galaxy/authnz/psa_authnz.py` maps most providers straight to social-core classes, which extend `OpenIdConnectAuth` rather than `GalaxyOpenIdConnect`. I called `refresh_token()` on every entry in `BACKENDS` at the PR head, with social-auth-core 5.2.0 (the pinned version) and discovery metadata advertising both basic and post:

| Providers | Login | Refresh |
| --- | --- | --- |
| `oidc`, `keycloak`, `cilogon`, `auth0` | Basic | Basic (fixed) |
| `lifescience`, `cesid`, `elixir`, `einfracz`, `nfdi`, `egi_checkin`, `helmholtz`, `globus`, `google`, `okta` | Basic | body (unchanged) |
| `tapis` | Basic | body (unchanged, see P2 1) |
| `azure` | body | n/a, `refresh_azure` uses msal |

- The PR description names LifeScienceLogin. `lifescience` is `social_core.backends.lifescience.LifeScienceOpenIdConnect`, and its live discovery document advertises `client_secret_basic`.
- The description's other example is CAS. `cesid` is a CAS server (`https://login.cesid.cesnet.cz/cas/oidc`) that also advertises `client_secret_basic`.
- Globus advertises only `client_secret_basic`, so its refresh uses a method it doesn't list.

The failure is quiet: `refresh_expiring_oidc_tokens_for_provider` logs a warning for the HTTP error and returns `reauthentication_required: False`, so tokens go stale.

Suggested fix: move the two methods, unchanged, into a mixin on `BaseOAuth2`. `GalaxyOpenIdConnect` uses it, and the ten social-core backends get thin Galaxy subclasses, as `auth0.py` already does:

```python
class RefreshTokenClientAuthMixin(BaseOAuth2):
    def refresh_token_params(...): ...
    def refresh_token_auth(...): ...

class GalaxyOpenIdConnect(RefreshTokenClientAuthMixin, OpenIdConnectAuth): ...
class GalaxyLifeScienceOpenIdConnect(RefreshTokenClientAuthMixin, LifeScienceOpenIdConnect): ...
```

I tried this mixin on every `BACKENDS` entry except `azure`; all then refresh with Basic and no credentials in the body. Two constraints:

- Keep `OpenIdConnect` in the subclass names. `PSAAuthnz._is_oidc_backend` matches on the class path.
- Use the mixin rather than rebasing these providers on `GalaxyOpenIdConnect`, which would also make them honor `pkce_support`, a separate behavior change.

Test: parametrize the new refresh test over `BACKENDS` (minus `azure`), comparing the refresh auth with `use_basic_auth()`. That fails now and covers providers added later.

### P2 1: `TapisOAuth2` is affected, and the mixin alone won't fix it

This answers the question in the PR comments. `TapisOAuth2` sets `USE_BASIC_AUTH = True`, so login uses Basic and refresh sends `client_id`/`client_secret` in the body. The Tapis authenticator's token handler reads body credentials from `client_id` and `client_key`, so from its source `client_secret` is ignored and the client lookup fails (not tested live). It needs the mixin.

Two further problems, both older than this PR, would still break the refresh:

- Tapis returns `refresh_token` as an object (`{"refresh_token": ..., "expires_in": ...}`). `restructure_response` stores that object, and `locate_token_expiration` reads its `expires_in`, so a refresh is attempted at half the refresh token's lifetime. The object is then form-encoded as `refresh_token=refresh_token&refresh_token=expires_in...`, never sending the token.
- The refresh response is nested under `result`, but only `do_auth` calls `restructure_response`. If a refresh did succeed, `extra_data` would store `access_token: None` over the old token.

Suggested fix: apply the mixin, send the inner token string in `refresh_token_params`, and call `restructure_response` from `process_refresh_token_response`. If nobody here can test against Tapis, at least apply the mixin and say in the PR that Tapis refresh needs more work.

## Checked, no finding

- social-auth-core 5.2.0 `BaseOAuth2.refresh_token()` calls both overridden hooks, and the signatures match. Current social-core master still sends body credentials, so an upgrade won't fix this.
- `use_basic_auth()` is the same decision the code exchange uses, including the `TOKEN_ENDPOINT_AUTH_METHOD` setting. The credentials are encoded the same way too.
- `auth0` gets the override through its MRO.
- Refresh resolves the backend from the same `BACKENDS` entry as login, so changing the map covers both.
- `util/config_templates.py` (file source and object store OAuth2) sends body credentials for both code exchange and refresh, so it is consistent.
- `test/unit/authnz/test_oidc_backends.py`: 37 passed. The new tests check the outgoing request and include the post-only case. Not tested against a live IdP.
