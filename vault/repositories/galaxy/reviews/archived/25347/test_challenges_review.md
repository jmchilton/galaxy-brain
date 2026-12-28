# Test review: galaxy#25347

- Profile: gx_test_challenger
- Model: Claude Opus 5.5
- Effort: low
- Reviewed commit: `74f698a401d878f078301cb05db8545d2374d501`

The unit tests cover the new methods and two of the four fail without them. They don't show that the methods are reached: by default, only `auth0` both inherits the fix and refreshes. Details and the test plan are in [test_challenges_debrief.md](test_challenges_debrief.md).

## P2 1: The fix doesn't reach the `lifescience` provider

The PR description says this matters for LifeScienceLogin. Galaxy's `lifescience` provider loads social-core's `LifeScienceOpenIdConnect`, which doesn't inherit from `GalaxyOpenIdConnect`. A probe at this commit showed it choosing Basic for login and still refreshing with the credentials in the body.

The same inheritance gap applies to `google`, `globus`, `elixir`, `einfracz`, `cesid`, `nfdi`, `okta`, `egi_checkin` and `helmholtz`.

**Fix:** move the two methods into a mixin, as the description suggests for Tapis, and apply it to the stock OIDC backends, or at least `lifescience`. Run the Basic unit test against `lifescience` too. If LifeScienceLogin is meant to be configured as `oidc`, say so in the description; P2 2 then applies.

## P2 2: `oidc`, `keycloak` and `cilogon` never refresh by default

`PSAAuthnz.refresh()` returns early unless `extra_data` has `expires` or `expires_in`. These three backends inherit an `EXTRA_DATA` without either, so new logins store no expiry and the code in this PR is never called. `GalaxyAuth0OpenIdConnect` adds `expires_in` itself. Associations migrated from Custos have an expiry and do refresh.

The gap predates the PR, but the new tests hide it by calling `backend.refresh_token()` directly. It was confirmed by passing a token response through each backend's `extra_data()`, not against a running server.

**Fix:** add `expires_in` to `EXTRA_DATA` on `GalaxyOpenIdConnect`. This turns refresh on for these providers, so the author should confirm that is wanted in 26.2.

## P2 3: No integration test refreshes a token

`test/integration/oidc/test_auth_oidc.py` checks that a refresh token is stored, but never that Galaxy uses it. The Keycloak realm there already issues 6 second access tokens, so a test can log in, wait past half that, call `users/current`, and assert the stored `access_token` changed.

With the P2 2 fix this needs no setup and is red without that fix. Otherwise the test has to set `expires` on the association. Keycloak probably accepts both methods, so the unit tests still have to cover which one is sent.

## P3 1: Two of the four unit tests mostly cover social-core

`test_basic_auth_when_provider_lists_no_methods` and `test_explicit_auth_method_setting_wins` vary only the inputs to social-core's `use_basic_auth()`. Galaxy's code has two branches, which the other two tests cover.

**Fix:** drop these two.

## P3 2: Check the HTTP request instead of mocked kwargs

The tests patch `request` and inspect its kwargs. Without the fix they fail with an `AttributeError` on `None.username` instead of an assertion about credentials.

**Fix:** register the token endpoint with `responses`, already used in `test/unit/util/test_requests.py`, and assert on the `Authorization` header and form body. This also removes the `Mock` response.
