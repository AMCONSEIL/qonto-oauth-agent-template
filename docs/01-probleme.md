# 01 — The problem

A finance or operations team may want an AI assistant to help with banking and billing preparation without giving it broad financial authority.

Typical useful tasks include:

- reading organization and account metadata;
- reading transactions;
- finding missing supporting documents;
- reading customers and customer invoices;
- drafting accounting questions;
- preparing customer or invoice-draft payloads for human review.

The key distinction is that the assistant helps prepare and check work. It does not take final financial actions.

## Safety goal

The assistant should be useful inside the workflow while remaining technically unable, or at least operationally forbidden and gated, from doing high-impact actions such as payments, transfers, card management, invoice sending, invoice finalization, status changes, paid marking, or deletion.
