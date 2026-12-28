# Test challenges: galaxy#25347

Reviewed commit: `74f698a401d878f078301cb05db8545d2374d501`. Nothing in the PR was edited. No server or Keycloak was started.

## What the PR tests

One new class, `TestRefreshTokenClientAuthentication` in `test/unit/authnz/test_oidc_backends.py`, with four tests. All four pass. With the two new `GalaxyOpenIdConnect` methods deleted at collection time:

| Test | Without the fix | Verdict |
| --- | --- | --- |
| `test_basic_auth_when_provider_supports_it` | fails | keep |
| `test_basic_auth_when_provider_lists_no_methods` | fails | drop: only adds coverage of social-core's `use_basic_auth()` |
| `test_post_auth_when_provider_does_not_support_basic` | passes | keep: guards the unchanged `client_secret_post` path |
| `test_explicit_auth_method_setting_wins` | passes | drop: only adds coverage of social-core's `use_basic_auth()` |

The failures are `AttributeError: 'NoneType' object has no attribute 'username'`, not an assertion on the credentials.

## Challenges

- **Right layer?** Unit tests are reasonable for choosing the method. The test Keycloak client probably accepts Basic and POST alike, so a Keycloak test would likely pass without the fix.
- **Mocks.** The tests patch `request` and inspect its kwargs. `responses` is already a test dependency (see `test/unit/util/test_requests.py`) and would check the real `Authorization` header and body.
- **Same as login?** The class docstring claims parity with the code exchange, but nothing exercises the code exchange.
- **Integration.** `test/integration/oidc/test_auth_oidc.py` checks that a refresh token is stored, never that it is used. No test refreshes against a real provider.
- **E2E/Selenium.** Not needed; there is no UI change.

## Does the tested code run in production?

An offline probe instantiated every entry in `psa_authnz.BACKENDS` and passed a token response with `expires_in: 6` through `extra_data()`:

| Providers | Inherit the fix | Expiry stored by default |
| --- | --- | --- |
| `oidc`, `keycloak`, `cilogon` | yes | no |
| `auth0` | yes | yes |
| `google`, `globus`, `elixir`, `lifescience`, `einfracz`, `cesid`, `nfdi`, `okta`, `egi_checkin`, `helmholtz` | no | yes |
| `tapis` | no | no |
| `azure` | no (own refresh path) | yes |

`PSAAuthnz.refresh()` returns `False` when no expiry is stored. So by default only `auth0` both inherits the fix and reaches it. Associations migrated from Custos also have an `expires` value.

For `lifescience`, the probe confirmed `use_basic_auth()` is true while the refresh still sends `client_id` and `client_secret` in the body with `auth=None`.

## Test plan

1. Keep one Basic and one POST unit test, rewritten with `responses`. Drop the other two.
2. Run the Basic case against `lifescience` as well as `keycloak`. The `lifescience` case is red at this commit.
3. Add a Keycloak integration test that refreshes a stored token:
   - log in with `_login_via_keycloak`, then load the `UserAuthnzToken`;
   - if expiry storage is fixed, wait past half of the realm's 6 second token lifetime; otherwise set `extra_data["expires"] = 1`, as the Custos migration does, and wait a second;
   - `GET users/current` with the session, reload the association, and assert `access_token` changed.

   It is not expected to be red without the authentication change. It shows that a real provider accepts the new request, and without the `expires` workaround it is red on the missing expiry.
