# 06 — Human in the loop

The assistant can prepare work, but a human remains responsible for external actions.

## Before any write

Require explicit approval of:

- environment;
- endpoint;
- exact command;
- exact JSON payload;
- confirmation that no other write will be called.

## Ambiguous approval is not enough

Messages like “OK”, “looks good”, or “prepare it” should not trigger a write. Require an explicit phrase that authorizes the exact action.

## Never automate final financial actions

The assistant should not send, finalize, mark paid, delete, pay, transfer, create payment links, manage cards, or manage beneficiaries.

## Recommended write flow

1. Prepare payload.
2. Redact and review.
3. Human validates exact payload.
4. Execute only the approved command.
5. Report result with sensitive data redacted.
