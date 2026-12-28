"""
==============================================================================
SYJ GST Invoice Reconciliation Tool
------------------------------------------------------------------------------

File        : models/invoice.py
Purpose     : Canonical Invoice Model

This module defines the Invoice dataclass used throughout the application.

Every invoice imported from Excel is converted into an Invoice object before
validation and reconciliation.

Author      : SYJ Open Source
License     : MIT
Version     : 1.0.0
==============================================================================
"""

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from typing import Optional


@dataclass(slots=True)
class Invoice:
    """
    Represents a single GST invoice.

    Every invoice from every Excel source is converted into this
    standardized object.
    """

    # Supplier Information
    supplier_name: str = ""

    gstin: str = ""

    # Invoice Information
    invoice_number: str = ""

    invoice_date: Optional[date] = None

    # Tax Values
    taxable_value: Decimal = Decimal("0.00")

    gst_rate: Decimal = Decimal("0.00")

    cgst: Decimal = Decimal("0.00")

    sgst: Decimal = Decimal("0.00")

    igst: Decimal = Decimal("0.00")

    cess: Decimal = Decimal("0.00")

    total_amount: Decimal = Decimal("0.00")

    # Explicit document kind; credit notes use negative signed amounts.
    document_type: str = "INVOICE"

    # Metadata

    source: str = ""

    row_number: int = 0

    validation_errors: list[str] = field(default_factory=list)

    reconciliation_status: str = ""

    remarks: str = ""

    # GSTR-2B provenance; status is source data, never inferred.
    ims_status: str = "Not supplied by source"

    # GSTN itcavl: Y/N mapped to available/unavailable; source omission is explicit.
    itc_availability: str = "not supplied by source"

    original_invoice_number: str = ""

    original_invoice_date: str = ""

    amendment_table: str = ""

    def total_gst(self) -> Decimal:
        """
        Returns the total GST amount.
        """

        return self.cgst + self.sgst + self.igst + self.cess

    def expected_total(self) -> Decimal:
        """
        Returns the expected invoice total.
        """

        return self.taxable_value + self.total_gst()

    def invoice_key(self) -> str:
        """
        Returns the primary reconciliation key.
        """

        prefix = "" if self.document_type == "INVOICE" else f"{self.document_type}|"
        return (
            prefix + f"{self.gstin.strip().upper()}|"
            f"{self.invoice_number.strip().upper()}"
        )

    def is_valid(self) -> bool:
        """
        Returns True if no validation errors exist.
        """

        return len(self.validation_errors) == 0

    def add_error(self, message: str) -> None:
        """
        Adds a validation error.
        """

        if message not in self.validation_errors:
            self.validation_errors.append(message)

    def clear_errors(self) -> None:
        """
        Removes all validation errors.
        """

        self.validation_errors.clear()

    def to_dict(self) -> dict:
        """
        Converts the invoice into a dictionary.
        Useful for exporting reports.
        """

        return {
            "supplier_name": self.supplier_name,
            "gstin": self.gstin,
            "invoice_number": self.invoice_number,
            "invoice_date": (
                self.invoice_date.isoformat()
                if self.invoice_date
                else ""
            ),
            "taxable_value": float(self.taxable_value),
            "gst_rate": float(self.gst_rate),
            "cgst": float(self.cgst),
            "sgst": float(self.sgst),
            "igst": float(self.igst),
            "cess": float(self.cess),
            "total_amount": float(self.total_amount),
            "source": self.source,
            "ims_status": self.ims_status,
            "itc_availability": self.itc_availability,
            "original_invoice_number": self.original_invoice_number,
            "original_invoice_date": self.original_invoice_date,
            "amendment_table": self.amendment_table,
            "row_number": self.row_number,
            "status": self.reconciliation_status,
            "remarks": self.remarks,
        }

    def __str__(self) -> str:
        """
        Human-readable invoice representation.
        """

        return (
            f"Invoice("
            f"GSTIN={self.gstin}, "
            f"Invoice={self.invoice_number}, "
            f"Total={self.total_amount}"
            f")"
        )
