# 0015 Okta for authentication

Status: Accepted · 2026-12-14

## Context
The company already uses Okta, and the LiteLLM proxy is behind Okta (0003). The first spec left authentication
open (open question #7) and defaulted to local bearer tokens.

## Decision
The platform keeps no credentials of its own.
- People sign in to the UI with Okta OIDC (authorization code with PKCE).
- Consuming systems use Okta client credentials. Each Okta client id is registered against one application.
- The API checks Okta access tokens against JWKS, issuer, audience and expiry.
- Roles (`admin`, `editor`, `viewer`) come from Okta groups, using a mapping held in configuration.
- `AUTH_MODE=dev`, allowed only with `ENV=local`, stands in until the Okta values are provided (open question #14).

The platform's own Okta client, which fetches tokens for the model proxy, is separate from user tokens. A user's
token is never forwarded to the proxy.

## Consequences
- There is no login form, password store or token-issuing endpoint to build.
- The `users` table is filled on first sign-in. `api_clients` maps Okta clients to applications.
- Changing a role means changing Okta group membership; the new role applies from the next sign-in.
