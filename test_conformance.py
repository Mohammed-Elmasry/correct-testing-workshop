"""
CORRECT — Conformance
=====================
Does the value conform to an expected format, protocol, or rule?

Ask yourself: "Is the shape of this data what the system expects?"
Common techniques: regex validation, type checks, boundary format checks.
"""
import pytest
from order_service import validate_sku, validate_customer_id, validate_email, validate_order_id


class TestSkuConformance:
    """SKU must be exactly: 3 uppercase letters, a dash, then 5 digits."""

    def test_valid_sku_is_accepted(self):
        assert validate_sku("ABC-12345") is True

    def test_sku_with_too_few_letters_is_rejected(self):
        # AB-12345 — only 2 letters before the dash
        assert validate_sku("AB-12345") is False

    def test_sku_with_too_many_letters_is_rejected(self):
        # ABCD-12345 — 4 letters before the dash
        assert validate_sku("ABCD-12345") is False

    def test_sku_with_wrong_digit_count_is_rejected(self):
        # ABC-1234 — only 4 digits, not 5
        assert validate_sku("ABC-1234") is False

    def test_sku_with_lowercase_letters_is_rejected(self):
        # Pattern requires uppercase; lowercase should fail
        assert validate_sku("abc-12345") is False


class TestEmailConformance:
    """Email must have a non-empty local part, an @, and a domain with a dot."""

    def test_valid_email_is_accepted(self):
        assert validate_email("user@example.com") is True

    def test_email_missing_at_symbol_is_rejected(self):
        assert validate_email("userexample.com") is False

    def test_email_missing_domain_is_rejected(self):
        assert validate_email("user@") is False


class TestCustomerIdConformance:
    """Customer ID must start with CUST- followed by exactly 6 uppercase alphanumerics."""

    def test_valid_customer_id_is_accepted(self):
        assert validate_customer_id("CUST-AB1234") is True

    def test_customer_id_with_wrong_prefix_is_rejected(self):
        assert validate_customer_id("USER-AB1234") is False

    def test_customer_id_with_too_short_suffix_is_rejected(self):
        # Only 5 chars after the dash — should be 6
        assert validate_customer_id("CUST-AB123") is False
