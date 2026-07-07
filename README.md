# qonto-oauth-agent-template

Public-ready educational template for connecting an AI agent to Qonto with a direct OAuth integration, explicit scopes, endpoint allowlisting, strong redaction, and human validation before any write.

This repository is intentionally generic. It contains no real organization data, no real Qonto identifiers, no OAuth tokens, no bank details, no screenshots, and no raw logs.

## Independent educational project

This project is not affiliated with, endorsed by, or maintained by Qonto.
Qonto is a trademark of its respective owner.
This repository is an educational template for OAuth-based integrations.
Always refer to the official Qonto documentation before using it.

This is not an official SDK and should not be presented as official Qonto software.

## Core message

The agent prepares.
The human approves.
The agent does not pay, send, finalize, or delete.

## What this template demonstrates

- A generic AI-agent accounting/billing preparation use case.
- Why a team may choose direct OAuth for a narrow assistant workflow.
- How to separate read-only access from invoice-draft preparation.
- How to make endpoint allowlisting the primary safety boundary.
- How to redact IBANs, BICs, monetary values, URLs, and tokens before agent-visible output.
- How to require explicit human approval before any write.
- How to start in sandbox and validate redaction before production.
- How to use production first for read-only validation, even when the OAuth profile includes draft-write scopes.

## OAuth profiles

`readonly` is for read-only workflows.

`billing-draft` is for reading data and preparing customers or invoice drafts after explicit human approval. It includes customer and invoice-draft write scopes, but the connector still does not implement payment, send, finalize, status, mark-paid, or delete operations.

## What the agent is not allowed to do

The agent must not pay, initiate transfers, manage cards, manage beneficiaries, create payment links, manage SEPA debits, manage team members, manage supplier invoices, send invoices, finalize invoices, mark invoices as paid, change invoice statuses, or delete clients/invoices.

## Structure

```text
docs/      Educational documentation
examples/  Anonymized connector and payload examples
```

## Production warning

This is a template, not legal, banking, accounting, or security advice. Before using this in production, review the current Qonto API documentation, your organization's plan and permissions, your legal/accounting obligations, and your internal approval process.
