Risks are minimal - this change adds no API, configuration option, or stored data, and reverting it restores the old refresh request (a two-way door).

<details><summary>Risk Details</summary>

- Token refresh changes for every provider built on `GalaxyOpenIdConnect` (generic OIDC, Keycloak, CILogon, Auth0), not only the ones that reject it today. Any that advertise `client_secret_basic`, or list no methods, move from credentials in the body to HTTP Basic.
- A provider that accepted Basic at login but only body credentials at refresh would stop refreshing. This is unlikely, since both requests normally use the same token endpoint and login already uses Basic there.
- A failure would show up later than login, when a token reaches half its lifetime, so a successful login alone doesn't prove the change works.
- Galaxy's code has no reference to `TOKEN_ENDPOINT_AUTH_METHOD`, the setting that overrides the choice, so admins may have no easy way to switch an affected provider back.
- The unit tests mock the HTTP request; they don't show that a real provider accepts the new refresh.

</details>

<details><summary>Risk Review Advice</summary>

The main thing to consider is how widely this applies on a release branch. A real refresh against one of the providers that was failing (CAS or the new LifeScience Login) and one that already worked (such as Keycloak or CILogon) would cover most of the remaining uncertainty.

</details>
