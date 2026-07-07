# 03 — Scopes

## readonly profile

Use this when the assistant only needs read access.

```text
offline_access
organization.read
attachment.read
client.read
client_invoices.read
product.read
```

## billing-draft profile

Use this when the assistant may prepare customer records and invoice drafts after explicit human approval.

```text
offline_access
organization.read
attachment.read
client.read
client.write
client_invoices.read
client_invoice.write
product.read
```

## Excluded scopes

The template excludes scopes related to payments, transfers, cards, beneficiaries, SEPA, payment links, members, teams, supplier invoices, attachment writes, product writes, and cash-flow category writes.

Examples:

```text
payment.write
beneficiary.trust
card.write
bank_account.write
internal_transfer.write
international_transfer.write
request_transfers.write
payment_link.write
sepa_direct_debit.write
membership.write
team.write
supplier_invoice.write
cash_flow_category.write
attachment.write
product.write
```
