# 07 — Sandbox to Production checklist

## Sandbox

- Create a sandbox OAuth app.
- Request only the scopes needed for the test profile.
- Store local OAuth config outside Git.
- Generate auth URL.
- Inspect consent screen.
- Exchange code for tokens only after consent review.
- Test read endpoints first.
- Validate redaction with real-shaped but non-public output.
- Test write endpoints only with test data and explicit approval.

## Production

- Create a production OAuth app with the selected profile.
- Re-check scopes in the provider UI.
- Store production tokens separately from sandbox tokens.
- Test only read endpoints first.
- Confirm redaction again in production.
- Do not perform production writes until there is a separate approval with exact payload.

## Stop conditions

Stop if consent shows unexpected scopes, if redaction leaks sensitive fields, if the endpoint differs from the approved endpoint, or if an API error suggests missing business data that would require a new write.
