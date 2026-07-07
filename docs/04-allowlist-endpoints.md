# 04 — Allowlisted endpoints

The connector should expose only a small set of explicit operations. Avoid implementing a generic `request(method, path)` command that an agent can call with arbitrary paths.

## Typical read operations

```text
GET /organization
GET /bank_accounts
GET /transactions
GET /transactions/{transaction_id}
GET /statements
GET /statements/{statement_id}
GET /transactions/{transaction_id}/attachments
GET /attachments/{attachment_id}
GET /clients
GET /clients/{client_id}
GET /client_invoices
GET /client_invoices/{client_invoice_id}
GET /products
GET /products/{product_id}
```

## Optional draft-preparation writes

Only after explicit human validation:

```text
POST /clients
PATCH /clients/{client_id}
POST /client_invoices
PATCH /client_invoices/{client_invoice_id}
```

## Do not implement

```text
send invoice
finalize invoice
change invoice status
mark invoice as paid
delete invoice
delete client
payment link
card management
transfer
beneficiary management
SEPA debit
team/member management
supplier invoice write
cash-flow category write
```
