"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/conftest.py
Purpose     : Shared pytest fixtures

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from pathlib import Path

import pytest

from models.invoice import Invoice


# ============================================================================
# TEST PATHS
# ============================================================================


@pytest.fixture(scope="session")
def project_root() -> Path:
    """
    Return project root directory.
    """

    return Path(__file__).resolve().parent.parent


@pytest.fixture(scope="session")
def datasets_dir(
    project_root: Path,
) -> Path:
    """
    Return datasets directory.
    """

    return (
        project_root
        / "tests"
        / "datasets"
    )


# ============================================================================
# SAMPLE INVOICES
# ============================================================================


@pytest.fixture
def supplier_invoice() -> Invoice:
    """
    Standard supplier invoice.
    """

    return Invoice(
        gstin="29ABCDE1234F1ZW",
        invoice_number="INV001",
        invoice_date="2026-04-01",
        taxable_value=1000,
        cgst=90,
        sgst=90,
        igst=0,
        cess=0,
        total_amount=1180,
    )

# ============================================================================
# ADDITIONAL SAMPLE INVOICES
# ============================================================================


@pytest.fixture
def purchase_invoice() -> Invoice:
    """
    Standard purchase invoice matching supplier_invoice.
    """

    return Invoice(
        gstin="29ABCDE1234F1ZW",
        invoice_number="INV001",
        invoice_date="2026-04-01",
        taxable_value=1000,
        cgst=90,
        sgst=90,
        igst=0,
        cess=0,
        total_amount=1180,
    )


@pytest.fixture
def mismatched_invoice() -> Invoice:
    """
    Purchase invoice with intentional differences.
    """

    return Invoice(
        gstin="29ABCDE1234F1ZW",
        invoice_number="INV001",
        invoice_date="2026-04-01",
        taxable_value=1050,
        cgst=95,
        sgst=95,
        igst=0,
        cess=0,
        total_amount=1240,
    )


# ============================================================================
# INVOICE COLLECTIONS
# ============================================================================


@pytest.fixture
def supplier_invoices(
    supplier_invoice: Invoice,
) -> list[Invoice]:
    """
    Supplier invoice collection.
    """

    return [
        supplier_invoice,
    ]


@pytest.fixture
def purchase_invoices(
    purchase_invoice: Invoice,
) -> list[Invoice]:
    """
    Purchase invoice collection.
    """

    return [
        purchase_invoice,
    ]


@pytest.fixture
def duplicate_supplier_invoices(
    supplier_invoice: Invoice,
) -> list[Invoice]:
    """
    Supplier invoices containing duplicates.
    """

    return [
        supplier_invoice,
        supplier_invoice,
    ]

# ============================================================================
# TEMPORARY PATHS
# ============================================================================


@pytest.fixture
def temp_report_dir(
    tmp_path: Path,
) -> Path:
    """
    Temporary report directory.
    """

    report_dir = (
        tmp_path
        / "reports"
    )

    report_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    return report_dir


@pytest.fixture
def temp_output_file(
    temp_report_dir: Path,
) -> Path:
    """
    Temporary report file path.
    """

    return (
        temp_report_dir
        / "Mismatch_Report.xlsx"
    )


# ============================================================================
# COMMON TEST DATA
# ============================================================================


@pytest.fixture(scope="session")
def sample_gstin() -> str:
    """
    Standard GSTIN used across tests.
    """

    return "29ABCDE1234F1ZW"


@pytest.fixture(scope="session")
def sample_invoice_number() -> str:
    """
    Standard invoice number.
    """

    return "INV001"


@pytest.fixture(scope="session")
def sample_invoice_date() -> str:
    """
    Standard invoice date.
    """

    return "2026-04-01"


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================


def pytest_configure(
    config,
) -> None:
    """
    Configure pytest session.
    """

    config.addinivalue_line(
        "markers",
        "slow: marks slow-running tests",
    )

    config.addinivalue_line(
        "markers",
        "integration: integration tests",
    )

    config.addinivalue_line(
        "markers",
        "performance: performance benchmarks",
    )


__all__ = [
    "project_root",
    "datasets_dir",
    "supplier_invoice",
    "purchase_invoice",
    "mismatched_invoice",
    "supplier_invoices",
    "purchase_invoices",
    "duplicate_supplier_invoices",
    "temp_report_dir",
    "temp_output_file",
]
