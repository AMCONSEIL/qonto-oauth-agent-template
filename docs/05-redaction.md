# 05 — Redaction

All API responses should be redacted before being shown to an AI agent, chat channel, logs, or reports.

## Redact fully

```text
access_token
refresh_token
client_secret
authorization code
state
IBAN
BIC / SWIFT
monetary amounts
balances
invoice URLs
file URLs
attachment URLs
logo URLs
```

## Monetary and balance fields

Any amount or balance field should become exactly `[REDACTED]`, without partial numeric fragments.

Examples:

```text
balance
balance_cents
authorized_balance
authorized_balance_cents
amount
amount_cents
total_amount
total_amount_cents
vat_amount
vat_amount_cents
total_vat
total_vat_cents
paid_amount
paid_amount_cents
amount_paid
amount_paid_cents
due_amount
due_amount_cents
settled_balance
settled_balance_cents
local_amount
local_amount_cents
unit_price
unit_price_cents
subtotal
subtotal_cents
deposit_amount
stamp_duty_amount
```

## Suggested placeholders

```text
[REDACTED]
[IBAN_REDACTED]
[BIC_REDACTED]
```

## Avoid partial leaks

Do not output fragments such as first/last digits of IBANs, BICs, balances, or invoice URLs. Partial values can still be sensitive or linkable.

## Nested fields

Redaction must cover nested objects too, for example:

```text
payment_methods[].iban
logo.small
logo.medium
logo.original
items[].unit_price
items[].subtotal
```
