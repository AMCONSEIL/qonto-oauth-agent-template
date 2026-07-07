#!/usr/bin/env python3
"""Anonymized Qonto OAuth connector template.

Educational example only. Review the current Qonto API documentation before use.
No real credentials, tokens, account identifiers, customer data, or logs belong in
this file or repository.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.parse
from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional

import requests

QONTO_API_BASE = {
    "sandbox": "https://thirdparty-sandbox.staging.qonto.co/v2",
    "production": "https://thirdparty.qonto.com/v2",
}
QONTO_AUTH_URL = {
    "sandbox": "https://oauth-sandbox.staging.qonto.co/oauth2/auth",
    "production": "https://oauth.qonto.com/oauth2/auth",
}
QONTO_TOKEN_URL = {
    "sandbox": "https://oauth-sandbox.staging.qonto.co/oauth2/token",
    "production": "https://oauth.qonto.com/oauth2/token",
}

READONLY_SCOPES = [
    "offline_access",
    "organization.read",
    "attachment.read",
    "client.read",
    "client_invoices.read",
    "product.read",
]

BILLING_DRAFT_SCOPES = [
    "offline_access",
    "organization.read",
    "attachment.read",
    "client.read",
    "client.write",
    "client_invoices.read",
    "client_invoice.write",
    "product.read",
]

SCOPE_PROFILES = {
    "readonly": READONLY_SCOPES,
    "billing-draft": BILLING_DRAFT_SCOPES,
}

FORBIDDEN_SCOPES = {
    "attachment.write",
    "product.write",
    "payment.write",
    "beneficiary.trust",
    "card.write",
    "bank_account.write",
    "internal_transfer.write",
    "international_transfer.write",
    "request_transfers.write",
    "request_review.write",
    "payment_link.write",
    "sepa_direct_debit.write",
    "membership.write",
    "team.write",
    "supplier_invoice.write",
    "cash_flow_category.write",
}

ALLOWED_OPERATIONS: Mapping[str, Mapping[str, str]] = {
    "organization": {"method": "GET", "path": "/organization", "scope": "organization.read"},
    "bank_accounts": {"method": "GET", "path": "/bank_accounts", "scope": "organization.read"},
    "transactions": {"method": "GET", "path": "/transactions", "scope": "organization.read"},
    "clients": {"method": "GET", "path": "/clients", "scope": "client.read"},
    "client": {"method": "GET", "path": "/clients/{client_id}", "scope": "client.read"},
    "client_invoices": {"method": "GET", "path": "/client_invoices", "scope": "client_invoices.read"},
    "client_invoice": {"method": "GET", "path": "/client_invoices/{client_invoice_id}", "scope": "client_invoices.read"},
    "products": {"method": "GET", "path": "/products", "scope": "product.read"},
    "create_client": {"method": "POST", "path": "/clients", "scope": "client.write"},
    "update_client": {"method": "PATCH", "path": "/clients/{client_id}", "scope": "client.write"},
    "create_client_invoice": {"method": "POST", "path": "/client_invoices", "scope": "client_invoice.write"},
    "update_client_invoice": {"method": "PATCH", "path": "/client_invoices/{client_invoice_id}", "scope": "client_invoice.write"},
}

FORBIDDEN_OPERATION_WORDS = {
    "send",
    "finalize",
    "status",
    "paid",
    "delete",
    "payment_link",
    "card",
    "transfer",
    "beneficiary",
    "sepa",
    "team",
    "membership",
    "supplier_invoice",
    "cash_flow_category",
    "upload",
    "attachment_upload",
    "attachment_delete",
}

WRITE_OPERATIONS = {
    "create_client",
    "update_client",
    "create_client_invoice",
    "update_client_invoice",
}

MONETARY_KEYS = {
    "amount",
    "amount_cents",
    "balance",
    "balance_cents",
    "authorized_balance",
    "authorized_balance_cents",
    "settled_balance",
    "settled_balance_cents",
    "local_amount",
    "local_amount_cents",
    "total_amount",
    "total_amount_cents",
    "vat_amount",
    "vat_amount_cents",
    "total_vat",
    "total_vat_cents",
    "unit_price",
    "unit_price_cents",
    "subtotal",
    "subtotal_cents",
    "paid_amount",
    "paid_amount_cents",
    "amount_paid",
    "amount_paid_cents",
    "due_amount",
    "due_amount_cents",
    "deposit_amount",
    "stamp_duty_amount",
}
URL_KEYS = {"url", "invoice_url", "download_url", "file_url", "attachment_url"}
BIC_KEYS = {"bic", "swift_bic", "bank_identifier", "counterparty_bank_identifier"}


def redact(obj: Any, key: str = "") -> Any:
    """Redact sensitive values before output."""
    k = key.lower()
    if k in MONETARY_KEYS or k in URL_KEYS:
        return "[REDACTED]"
    if "iban" in k:
        return "[IBAN_REDACTED]"
    if k in BIC_KEYS:
        return "[BIC_REDACTED]"
    if k in {"small", "medium", "original"} and isinstance(obj, str) and obj.startswith(("http://", "https://")):
        return "[REDACTED]"
    if isinstance(obj, dict):
        return {child_key: redact(child_value, child_key) for child_key, child_value in obj.items()}
    if isinstance(obj, list):
        return [redact(item, key) for item in obj]
    if isinstance(obj, str):
        obj = re.sub(r"Bearer\s+\S+", "Bearer [REDACTED]", obj, flags=re.I)
        obj = re.sub(r"\b[A-Z]{2}\d{2}[A-Z0-9]{10,30}\b", "[IBAN_REDACTED]", obj)
    return obj


def validate_static_policy() -> None:
    if set(READONLY_SCOPES) & FORBIDDEN_SCOPES:
        raise AssertionError("readonly profile contains forbidden scopes")
    billing_forbidden = set(BILLING_DRAFT_SCOPES) & FORBIDDEN_SCOPES
    if billing_forbidden:
        raise AssertionError(f"billing-draft profile contains forbidden scopes: {billing_forbidden}")
    for operation, spec in ALLOWED_OPERATIONS.items():
        text = f"{operation} {spec['method']} {spec['path']}".lower()
        for word in FORBIDDEN_OPERATION_WORDS:
            if word in text:
                raise AssertionError(f"Forbidden endpoint marker in {operation}: {word}")


def build_auth_url(environment: str, client_id: str, redirect_uri: str, scope_profile: str, state: str) -> str:
    scopes = SCOPE_PROFILES[scope_profile]
    forbidden = set(scopes) & FORBIDDEN_SCOPES
    if forbidden:
        raise ValueError(f"Forbidden scopes requested: {sorted(forbidden)}")
    query = urllib.parse.urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": " ".join(scopes),
            "state": state,
        }
    )
    return f"{QONTO_AUTH_URL[environment]}?{query}"


def request_qonto(
    environment: str,
    access_token: str,
    operation: str,
    payload: Optional[Dict[str, Any]] = None,
    *,
    scope_profile: str = "readonly",
    human_approved: bool = False,
    **ids: str,
) -> Dict[str, Any]:
    """Call only an allowlisted operation.

    In a real implementation, load tokens from a local secret store excluded from Git.
    Write operations require the billing-draft profile and explicit human approval.
    """
    if operation not in ALLOWED_OPERATIONS:
        raise ValueError(f"Operation is not allowlisted: {operation}")
    if scope_profile not in SCOPE_PROFILES:
        raise ValueError(f"Unknown scope profile: {scope_profile}")
    if operation in WRITE_OPERATIONS:
        if scope_profile == "readonly":
            raise PermissionError(f"Write operation {operation} is blocked in readonly profile")
        if scope_profile != "billing-draft":
            raise PermissionError(f"Write operation {operation} requires billing-draft profile")
        if not human_approved:
            raise PermissionError(f"Write operation {operation} requires explicit human approval")

    spec = ALLOWED_OPERATIONS[operation]
    path = spec["path"].format(**ids)
    url = QONTO_API_BASE[environment] + path
    headers = {"Authorization": f"Bearer {access_token}", "Accept": "application/json"}
    method = spec["method"]
    response = requests.request(method, url, headers=headers, json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["self-test", "auth-url"])
    parser.add_argument("--environment", choices=["sandbox", "production"], default="sandbox")
    parser.add_argument("--scope-profile", choices=sorted(SCOPE_PROFILES), default="readonly")
    parser.add_argument("--client-id", default="example-client-id")
    parser.add_argument("--redirect-uri", default="http://127.0.0.1:8765/qonto/oauth/callback")
    parser.add_argument("--state", default="example-state-value")
    args = parser.parse_args()

    if args.command == "self-test":
        validate_static_policy()
        sample = {
            "iban": "EXAMPLE_IBAN_NOT_REAL",
            "nested_iban": "EXAMPLE_IBAN_NOT_REAL",
            "payment_methods": [{"iban": "EXAMPLE_IBAN_NOT_REAL"}],
            "bic": "EXAMPLEBIC",
            "swift_bic": "EXAMPLEBIC",
            "bank_identifier": "EXAMPLEBIC",
            "counterparty_bank_identifier": "EXAMPLEBIC",
            "amount": "123.45",
            "amount_cents": 12345,
            "balance": "999.99",
            "balance_cents": 99999,
            "authorized_balance": "999.99",
            "authorized_balance_cents": 99999,
            "settled_balance": "999.99",
            "settled_balance_cents": 99999,
            "local_amount": "123.45",
            "local_amount_cents": 12345,
            "total_amount": {"value": "123.45", "currency": "EUR"},
            "total_amount_cents": 12345,
            "vat_amount": {"value": "20.00", "currency": "EUR"},
            "vat_amount_cents": 2000,
            "total_vat": {"value": "20.00", "currency": "EUR"},
            "total_vat_cents": 2000,
            "paid_amount": "0.00",
            "paid_amount_cents": 0,
            "amount_paid": "0.00",
            "amount_paid_cents": 0,
            "due_amount": "123.45",
            "due_amount_cents": 12345,
            "deposit_amount": "10.00",
            "stamp_duty_amount": "1.00",
            "items": [{"unit_price": "123.45", "unit_price_cents": 12345, "subtotal": "123.45", "subtotal_cents": 12345}],
            "invoice_url": "https://example.invalid/invoice",
            "download_url": "https://example.invalid/download",
            "file_url": "https://example.invalid/file",
            "attachment_url": "https://example.invalid/attachment",
            "url": "https://example.invalid/generic",
            "logo": {
                "small": "https://example.invalid/logo-small.png",
                "medium": "https://example.invalid/logo-medium.png",
                "original": "https://example.invalid/logo-original.png",
            },
        }
        redacted = redact(sample)
        assert redacted["iban"] == "[IBAN_REDACTED]"
        assert redacted["nested_iban"] == "[IBAN_REDACTED]"
        assert redacted["payment_methods"][0]["iban"] == "[IBAN_REDACTED]"
        for key in BIC_KEYS:
            assert redacted[key] == "[BIC_REDACTED]"
        for key in MONETARY_KEYS:
            if key in redacted:
                assert redacted[key] == "[REDACTED]"
        assert redacted["items"][0]["unit_price"] == "[REDACTED]"
        assert redacted["items"][0]["unit_price_cents"] == "[REDACTED]"
        assert redacted["items"][0]["subtotal"] == "[REDACTED]"
        assert redacted["items"][0]["subtotal_cents"] == "[REDACTED]"
        assert redacted["logo"]["small"] == "[REDACTED]"
        assert redacted["logo"]["medium"] == "[REDACTED]"
        assert redacted["logo"]["original"] == "[REDACTED]"
        for operation in WRITE_OPERATIONS:
            try:
                request_qonto("sandbox", "example-token", operation, {}, scope_profile="readonly", human_approved=True)
            except PermissionError:
                pass
            else:
                raise AssertionError(f"{operation} should be blocked in readonly profile")
            try:
                request_qonto("sandbox", "example-token", operation, {}, scope_profile="billing-draft", human_approved=False)
            except PermissionError:
                pass
            else:
                raise AssertionError(f"{operation} should require human approval")
        print(json.dumps(redacted, indent=2))
        print("SELF_TEST_OK")
        return 0

    if args.command == "auth-url":
        print(build_auth_url(args.environment, args.client_id, args.redirect_uri, args.scope_profile, args.state))
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
