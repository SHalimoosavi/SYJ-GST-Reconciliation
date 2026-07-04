"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : tests/test_real_world_datasets.py
Purpose     : Real World GST Dataset Validation

Validates complete reconciliation behaviour using practical GST scenarios
encountered by accountants, CA firms and SMEs.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from __future__ import annotations

from decimal import Decimal

from models.invoice import Invoice

from core.cleaner import clean_invoices
from core.validator import validate_invoices
from core.duplicates import detect_duplicates
from core.matcher import match_invoices
from core.reconciler import reconcile
from core.calculator import calculate_statistics


# ============================================================================
# HELPERS
# ============================================================================


def invoice(
    *,
    gstin: str,
    number: str,
    date: str,
    taxable: str,
    cgst: str,
    sgst: str,
    igst: str = "0.00",
    cess: str = "0.00",
) -> Invoice:
    """
    Create a realistic GST invoice.
    """

    taxable_value = Decimal(taxable)

    total = (
        taxable_value
        + Decimal(cgst)
        + Decimal(sgst)
        + Decimal(igst)
        + Decimal(cess)
    )

    return Invoice(
        supplier_name="ABC Traders",
        gstin=gstin,
        invoice_number=number,
        invoice_date=date,
        taxable_value=taxable_value,
        gst_rate=Decimal("18"),
        cgst=Decimal(cgst),
        sgst=Decimal(sgst),
        igst=Decimal(igst),
        cess=Decimal(cess),
        total_amount=total,
    )


def execute_pipeline(
    supplier: list[Invoice],
    purchase: list[Invoice],
):
    """
    Execute the complete reconciliation pipeline in memory.
    """

    supplier = validate_invoices(
        clean_invoices(supplier)
    )

    purchase = validate_invoices(
        clean_invoices(purchase)
    )

    supplier_duplicates = detect_duplicates(
        supplier
    )

    purchase_duplicates = detect_duplicates(
        purchase
    )

    matches = match_invoices(
        supplier_duplicates.unique_invoices,
        purchase_duplicates.unique_invoices,
    )

    reconciliation = reconcile(
        matches
    )

    statistics = calculate_statistics(
        matches,
        reconciliation,
    )

    return (
        supplier_duplicates,
        purchase_duplicates,
        matches,
        reconciliation,
        statistics,
    )


# ============================================================================
# PERFECT RECONCILIATION
# ============================================================================


def test_real_world_perfect_reconciliation() -> None:
    """
    Typical monthly GST return where everything matches.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR002",
            date="2026-04-02",
            taxable="2500.00",
            cgst="225.00",
            sgst="225.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR002",
            date="2026-04-02",
            taxable="2500.00",
            cgst="225.00",
            sgst="225.00",
        ),
    ]

    _, _, _, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.perfect_matches == 2
    assert stats.mismatches == 0

    for result in reconciliation:
        assert result.is_match

# ============================================================================
# MISSING SUPPLIER INVOICE
# ============================================================================


def test_supplier_invoice_missing() -> None:
    """
    Supplier forgot to upload one invoice.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR002",
            date="2026-04-02",
            taxable="2000.00",
            cgst="180.00",
            sgst="180.00",
        ),
    ]

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 1
    assert stats.purchase_only == 1
    assert stats.supplier_only == 0
    assert len(matches.purchase_only) == 1
    assert len(reconciliation) == 1


# ============================================================================
# MISSING PURCHASE INVOICE
# ============================================================================


def test_purchase_invoice_missing() -> None:
    """
    Purchase register is missing one supplier invoice.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR002",
            date="2026-04-02",
            taxable="2500.00",
            cgst="225.00",
            sgst="225.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 1
    assert stats.supplier_only == 1
    assert stats.purchase_only == 0
    assert len(matches.supplier_only) == 1
    assert len(reconciliation) == 1


# ============================================================================
# DUPLICATE SUPPLIER UPLOAD
# ============================================================================


def test_supplier_duplicate_upload() -> None:
    """
    Supplier uploaded the same invoice twice.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR100",
            date="2026-04-10",
            taxable="3000.00",
            cgst="270.00",
            sgst="270.00",
        ),
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR100",
            date="2026-04-10",
            taxable="3000.00",
            cgst="270.00",
            sgst="270.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR100",
            date="2026-04-10",
            taxable="3000.00",
            cgst="270.00",
            sgst="270.00",
        ),
    ]

    supplier_duplicates, _, matches, _, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert supplier_duplicates.duplicate_count == 1
    assert supplier_duplicates.duplicate_invoice_count == 2
    assert stats.matched_total == 0
    assert len(matches.matched) == 0


# ============================================================================
# DUPLICATE PURCHASE ENTRY
# ============================================================================


def test_purchase_duplicate_entry() -> None:
    """
    Purchase register contains the same invoice twice.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR200",
            date="2026-04-20",
            taxable="1500.00",
            cgst="135.00",
            sgst="135.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR200",
            date="2026-04-20",
            taxable="1500.00",
            cgst="135.00",
            sgst="135.00",
        ),
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR200",
            date="2026-04-20",
            taxable="1500.00",
            cgst="135.00",
            sgst="135.00",
        ),
    ]

    _, purchase_duplicates, matches, _, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert purchase_duplicates.duplicate_count == 1
    assert purchase_duplicates.duplicate_invoice_count == 2
    assert stats.matched_total == 0
    assert len(matches.matched) == 0


# ============================================================================
# MULTI-VENDOR MONTHLY RECONCILIATION
# ============================================================================


def test_multiple_vendors_month() -> None:
    """
    Typical month with invoices from multiple vendors.
    """

    supplier = [
        invoice(
            gstin="29AAAAA1111A1Z5",
            number="A001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29BBBBB2222B1Z5",
            number="B001",
            date="2026-04-02",
            taxable="2000.00",
            cgst="180.00",
            sgst="180.00",
        ),
        invoice(
            gstin="29CCCCC3333C1Z5",
            number="C001",
            date="2026-04-03",
            taxable="3000.00",
            cgst="270.00",
            sgst="270.00",
        ),
    ]

    purchase = supplier.copy()

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 3
    assert stats.perfect_matches == 3
    assert len(matches.matched) == 3
    assert len(reconciliation) == 3

# ============================================================================
# TAXABLE VALUE MISMATCH
# ============================================================================


def test_taxable_value_difference() -> None:
    """
    Supplier and purchase registers contain different taxable values.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR301",
            date="2026-04-05",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR301",
            date="2026-04-05",
            taxable="1200.00",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    _, _, _, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.mismatches == 1

    result = reconciliation[0]

    assert not result.is_match

    assert "Taxable Value" in result.mismatches


# ============================================================================
# GST AMOUNT MISMATCH
# ============================================================================


def test_cgst_sgst_difference() -> None:
    """
    CGST/SGST differs between supplier and purchase records.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR302",
            date="2026-04-06",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR302",
            date="2026-04-06",
            taxable="1000.00",
            cgst="100.00",
            sgst="100.00",
        ),
    ]

    _, _, _, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.mismatches == 1

    result = reconciliation[0]

    assert "CGST" in result.mismatches

    assert "SGST" in result.mismatches


# ============================================================================
# INVOICE DATE DIFFERENCE
# ============================================================================


def test_invoice_date_difference() -> None:
    """
    Invoice dates differ between supplier and purchase registers.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR303",
            date="2026-04-07",
            taxable="1500.00",
            cgst="135.00",
            sgst="135.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR303",
            date="2026-04-08",
            taxable="1500.00",
            cgst="135.00",
            sgst="135.00",
        ),
    ]

    _, _, _, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.mismatches == 1

    assert "Invoice Date" in reconciliation[0].mismatches


# ============================================================================
# INTERSTATE IGST TRANSACTION
# ============================================================================


def test_interstate_igst_invoice() -> None:
    """
    Interstate invoices should reconcile correctly using IGST.
    """

    supplier = [
        invoice(
            gstin="27ABCDE1234F1Z5",
            number="IGST001",
            date="2026-04-10",
            taxable="5000.00",
            cgst="0.00",
            sgst="0.00",
            igst="900.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="27ABCDE1234F1Z5",
            number="IGST001",
            date="2026-04-10",
            taxable="5000.00",
            cgst="0.00",
            sgst="0.00",
            igst="900.00",
        ),
    ]

    _, _, _, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.perfect_matches == 1

    assert reconciliation[0].is_match


# ============================================================================
# ROUNDING DIFFERENCE
# ============================================================================


def test_rounding_difference() -> None:
    """
    Small rounding differences should be detected consistently.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR304",
            date="2026-04-11",
            taxable="999.99",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="APR304",
            date="2026-04-11",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
    ]

    _, _, _, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.perfect_matches == 1

    assert stats.mismatches == 0

    assert reconciliation[0].is_match

# ============================================================================
# MIXED MONTH-END RECONCILIATION
# ============================================================================


def test_real_world_month_end_dataset() -> None:
    """
    Typical SME month containing matches, supplier-only invoices,
    purchase-only invoices and one mismatch.
    """

    supplier = [
        invoice(
            gstin="29AAAAA1111A1Z5",
            number="INV001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29AAAAA1111A1Z5",
            number="INV002",
            date="2026-04-02",
            taxable="2000.00",
            cgst="180.00",
            sgst="180.00",
        ),
        invoice(
            gstin="29BBBBB2222B1Z5",
            number="INV003",
            date="2026-04-03",
            taxable="1500.00",
            cgst="135.00",
            sgst="135.00",
        ),
        invoice(
            gstin="29CCCCC3333C1Z5",
            number="INV004",
            date="2026-04-04",
            taxable="1800.00",
            cgst="162.00",
            sgst="162.00",
        ),
    ]

    purchase = [
        invoice(
            gstin="29AAAAA1111A1Z5",
            number="INV001",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        ),
        invoice(
            gstin="29AAAAA1111A1Z5",
            number="INV002",
            date="2026-04-02",
            taxable="2100.00",
            cgst="180.00",
            sgst="180.00",
        ),
        invoice(
            gstin="29DDDDD4444D1Z5",
            number="INV005",
            date="2026-04-05",
            taxable="1200.00",
            cgst="108.00",
            sgst="108.00",
        ),
    ]

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 2

    assert stats.perfect_matches == 1

    assert stats.mismatches == 1

    assert stats.supplier_only == 2

    assert stats.purchase_only == 1

    assert len(reconciliation) == 2


# ============================================================================
# MULTI GSTIN DATASET
# ============================================================================


def test_multiple_gstin_dataset() -> None:
    """
    Reconciliation should work across multiple GSTINs.
    """

    supplier = []

    purchase = []

    for i in range(1, 11):

        gstin = f"29ABCDE{i:04d}F1Z5"

        supplier.append(
            invoice(
                gstin=gstin,
                number=f"INV{i:03d}",
                date="2026-04-15",
                taxable="1000.00",
                cgst="90.00",
                sgst="90.00",
            )
        )

        purchase.append(
            invoice(
                gstin=gstin,
                number=f"INV{i:03d}",
                date="2026-04-15",
                taxable="1000.00",
                cgst="90.00",
                sgst="90.00",
            )
        )

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 10

    assert stats.perfect_matches == 10

    assert len(matches.matched) == 10

    assert len(reconciliation) == 10


# ============================================================================
# LARGE MONTHLY DATASET
# ============================================================================


def test_large_monthly_dataset() -> None:
    """
    Simulate a realistic monthly reconciliation containing
    one hundred invoices.
    """

    supplier = []

    purchase = []

    for i in range(100):

        supplier.append(
            invoice(
                gstin="29ABCDE1234F1Z5",
                number=f"APR{i:04d}",
                date="2026-04-20",
                taxable="1000.00",
                cgst="90.00",
                sgst="90.00",
            )
        )

        purchase.append(
            invoice(
                gstin="29ABCDE1234F1Z5",
                number=f"APR{i:04d}",
                date="2026-04-20",
                taxable="1000.00",
                cgst="90.00",
                sgst="90.00",
            )
        )

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 100

    assert stats.perfect_matches == 100

    assert stats.mismatches == 0

    assert len(matches.matched) == 100

    assert len(reconciliation) == 100


# ============================================================================
# DUPLICATE DATASET
# ============================================================================


def test_large_duplicate_dataset() -> None:
    """
    Multiple duplicate uploads should be isolated before matching.
    """

    supplier = []

    purchase = []

    for i in range(20):

        supplier.append(
            invoice(
                gstin="29ABCDE1234F1Z5",
                number=f"DUP{i:03d}",
                date="2026-04-25",
                taxable="1000.00",
                cgst="90.00",
                sgst="90.00",
            )
        )

        supplier.append(
            invoice(
                gstin="29ABCDE1234F1Z5",
                number=f"DUP{i:03d}",
                date="2026-04-25",
                taxable="1000.00",
                cgst="90.00",
                sgst="90.00",
            )
        )

    supplier_duplicates, _, matches, _, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert supplier_duplicates.duplicate_count == 20

    assert supplier_duplicates.duplicate_invoice_count == 40

    assert stats.matched_total == 0

    assert len(matches.matched) == 0

# ============================================================================
# STRESS TESTS
# ============================================================================


def test_pipeline_is_order_independent() -> None:
    """
    Invoice ordering should not affect reconciliation results.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number=f"INV{i:03d}",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        )
        for i in range(20)
    ]

    purchase = list(reversed(supplier))

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 20
    assert stats.perfect_matches == 20
    assert len(matches.matched) == 20
    assert len(reconciliation) == 20


def test_pipeline_preserves_invoice_data() -> None:
    """
    Invoice data should remain unchanged after reconciliation.
    """

    supplier = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="SAFE001",
            date="2026-04-01",
            taxable="1234.56",
            cgst="111.11",
            sgst="111.11",
        ),
    ]

    purchase = [
        invoice(
            gstin="29ABCDE1234F1Z5",
            number="SAFE001",
            date="2026-04-01",
            taxable="1234.56",
            cgst="111.11",
            sgst="111.11",
        ),
    ]

    _, _, matches, _, _ = execute_pipeline(
        supplier,
        purchase,
    )

    supplier_invoice, purchase_invoice = matches.matched[0]

    assert supplier_invoice.invoice_number == "SAFE001"
    assert purchase_invoice.invoice_number == "SAFE001"

    assert supplier_invoice.taxable_value == Decimal("1234.56")
    assert purchase_invoice.taxable_value == Decimal("1234.56")


def test_empty_real_world_dataset() -> None:
    """
    Empty monthly datasets should produce empty statistics.
    """

    _, _, matches, reconciliation, stats = execute_pipeline(
        [],
        [],
    )

    assert stats.supplier_total == 0
    assert stats.purchase_total == 0
    assert stats.matched_total == 0
    assert stats.perfect_matches == 0
    assert stats.mismatches == 0

    assert len(matches.matched) == 0
    assert len(reconciliation) == 0


def test_large_unique_dataset() -> None:
    """
    Five hundred perfectly matching invoices should reconcile successfully.
    """

    supplier = []
    purchase = []

    for i in range(500):

        inv = invoice(
            gstin="29ABCDE1234F1Z5",
            number=f"LOAD{i:05d}",
            date="2026-04-01",
            taxable="1000.00",
            cgst="90.00",
            sgst="90.00",
        )

        supplier.append(inv)
        purchase.append(inv)

    _, _, matches, reconciliation, stats = execute_pipeline(
        supplier,
        purchase,
    )

    assert stats.matched_total == 500
    assert stats.perfect_matches == 500
    assert stats.mismatches == 0

    assert len(matches.matched) == 500
    assert len(reconciliation) == 500


# ============================================================================
# PUBLIC EXPORTS
# ============================================================================

__all__ = [
    "invoice",
    "execute_pipeline",
    "test_real_world_perfect_reconciliation",
    "test_supplier_invoice_missing",
    "test_purchase_invoice_missing",
    "test_supplier_duplicate_upload",
    "test_purchase_duplicate_entry",
    "test_multiple_vendors_month",
    "test_taxable_value_difference",
    "test_cgst_sgst_difference",
    "test_invoice_date_difference",
    "test_interstate_igst_invoice",
    "test_rounding_difference",
    "test_real_world_month_end_dataset",
    "test_multiple_gstin_dataset",
    "test_large_monthly_dataset",
    "test_large_duplicate_dataset",
    "test_pipeline_is_order_independent",
    "test_pipeline_preserves_invoice_data",
    "test_empty_real_world_dataset",
    "test_large_unique_dataset",
]
