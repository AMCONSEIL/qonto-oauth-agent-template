# 08 — Threat model

## Assets

- OAuth client credentials.
- Access and refresh tokens.
- Bank account metadata.
- Transactions and attachments.
- Customer and invoice data.
- Human approval decisions.

## Main risks

- Token leakage through logs or chat.
- Over-broad OAuth scopes.
- Generic request tool enabling arbitrary endpoints.
- Partial redaction leaks.
- Agent executing writes without human approval.
- Confusing draft preparation with official sending/finalization.

## Controls

- Store secrets outside Git.
- Use narrow OAuth profiles.
- Implement explicit endpoint allowlist.
- Redact before agent-visible output.
- Separate sandbox and production token stores.
- Require exact human approval before any write.
- Do not implement high-impact endpoints.

## Residual risks

Even with these controls, a write-capable profile can change customer or invoice-draft data if misused. Keep scopes minimal and audit every write.
