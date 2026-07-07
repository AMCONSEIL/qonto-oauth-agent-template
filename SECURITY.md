# Security Policy

## Independent educational project

This project is not official Qonto software. It is not affiliated with, endorsed by, or maintained by Qonto. Always refer to the official Qonto documentation before adapting the template.

## Never commit secrets

Never commit:

- `client.env`;
- `tokens.json`;
- `state.json`;
- OAuth client secrets;
- access tokens;
- refresh tokens;
- OAuth authorization codes;
- real state values;
- IBANs or BICs;
- raw banking data;
- raw logs;
- screenshots;
- vault directories.

Never paste OAuth codes, access tokens, refresh tokens, client secrets, IBANs, BICs, or raw API responses into chat tools.

## If in doubt

If a credential may have leaked:

1. Revoke the OAuth app connection.
2. Rotate client credentials if applicable.
3. Delete local tokens.
4. Audit logs for misuse.
5. Re-run redaction tests before reconnecting.

## Start safely

- Start in sandbox.
- Inspect the real consent screen.
- Keep scopes minimal.
- Test redaction with realistic response shapes.
- Validate read operations before any write.
- Require human approval before write actions.

## Human approval boundary

Any write operation must be prepared as a reviewable command and JSON payload. A human must explicitly approve the exact endpoint, environment, command, and payload before execution.

## Prohibited operation classes

This template intentionally excludes payment, transfer, card, beneficiary, SEPA, payment-link, team-member, supplier-invoice, attachment-upload, attachment-delete, invoice-send, invoice-finalize, invoice-status, mark-paid, delete-client, and delete-invoice flows.
