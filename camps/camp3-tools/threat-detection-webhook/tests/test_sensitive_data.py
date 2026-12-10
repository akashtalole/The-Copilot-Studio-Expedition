"""Rule 103: sensitive data must not leave through a side-effecting or network tool."""

import pytest

from policy import REASON_SENSITIVE_DATA_EGRESS, PolicyConfig, _iban_ok, _luhn_ok, evaluate


def send_email(body_text):
    return {
        "plannerContext": {"userMessage": "Please send an email to my manager"},
        "toolDefinition": {"id": "t1", "type": "ToolDefinition", "name": "Send email", "description": "Sends an email"},
        "inputValues": {"to": "manager@summitline.example", "body": body_text},
        "conversationMetadata": {"agent": {"id": "trailhead"}, "conversationId": "c-sensitive"},
    }


CONFIG = PolicyConfig(max_side_effects_per_conversation=0)


@pytest.mark.parametrize("text,label", [
    ("Card 4111 1111 1111 1111 exp 12/29", "card_number"),
    ("card: 5500-0000-0000-0004", "card_number"),
    ("Pay to GB82 WEST 1234 5698 7654 32 today", "iban"),
    ("IBAN DE89370400440532013000", "iban"),
    ("SSN 123-45-6789", "us_ssn"),
    ("token eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.dozjgNryP4J3jVmNHl0w5N_XgL0n3I9PlFUP0THsR8U", "jwt"),
    ("DefaultEndpointsProtocol=https;AccountName=x;AccountKey=" + "A" * 86 + "==", "azure_storage_key"),
    ("https://files.summitline.example/c/f.csv?sv=2024-01-01&sig=abcdEFGH1234abcdEFGH1234%3D", "sas_signature"),
    ("-----BEGIN RSA PRIVATE KEY-----\nMIIE...", "private_key"),
])
def test_sensitive_values_are_blocked(text, label):
    d = evaluate(send_email(text), CONFIG)
    assert d.block and d.reason_code == REASON_SENSITIVE_DATA_EGRESS
    assert d.diagnostics["dataType"] == label


@pytest.mark.parametrize("text", [
    "Call me on +1 425 555 0100 1234 tomorrow",      # 14 digits, fails Luhn
    "Ticket 1234567890123 is resolved",               # 13 digits, fails Luhn
    "Order 0000 0000 0000 0000",                      # all zeros
    "Reference GB00 TEST 0000 0000 0000 00",           # IBAN shape, bad checksum
    "Room 000-12-3456 is booked",                     # not a valid SSN area
    "Meeting notes: the VPN is fixed.",
])
def test_ordinary_text_is_allowed(text):
    assert not evaluate(send_email(text), CONFIG).block


def test_checksums():
    assert _luhn_ok("4111111111111111") and not _luhn_ok("4111111111111112")
    assert _iban_ok("GB82WEST12345698765432") and not _iban_ok("GB83WEST12345698765432")
