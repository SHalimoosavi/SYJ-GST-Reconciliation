# Report Screenshots

## Overview

The SYJ GST Invoice Reconciliation Tool generates a professional multi-sheet Excel workbook.

This document describes each worksheet and recommends screenshots for the project documentation.

---

# Dashboard

Recommended Screenshot:

```
docs/images/dashboard.png
```

Purpose:

Provides an executive overview of the reconciliation.

Contents:

- Total Supplier Invoices
- Total Purchase Invoices
- Perfect Matches
- Mismatches
- Supplier Only
- Purchase Only
- Match Percentage
- Mismatch Percentage

Recommended for:

- README
- GitHub Release
- Project website

---

# Summary

Recommended Screenshot:

```
docs/images/summary.png
```

Purpose:

Displays detailed reconciliation statistics.

Includes:

- Invoice totals
- Matching statistics
- Processing summary
- Dataset information

---

# Reconciliation

Recommended Screenshot:

```
docs/images/reconciliation.png
```

Purpose:

Displays every matched invoice.

Columns typically include:

- GSTIN
- Invoice Number
- Invoice Date
- Taxable Value
- GST Components
- Status
- Remarks

Useful for:

- Auditors
- Tax professionals
- Internal verification

---

# Supplier Only

Recommended Screenshot:

```
docs/images/supplier_only.png
```

Purpose:

Invoices present only in the supplier workbook.

Helps identify:

- Missing purchase records
- Upload issues
- Reconciliation gaps

---

# Purchase Only

Recommended Screenshot:

```
docs/images/purchase_only.png
```

Purpose:

Invoices present only in the purchase workbook.

Useful for identifying:

- Missing supplier invoices
- Data entry problems
- Incomplete submissions

---

# Duplicate Report

Recommended Screenshot:

```
docs/images/duplicates.png
```

Purpose:

Lists duplicate invoice groups.

Information includes:

- GSTIN
- Invoice Number
- Duplicate count
- Duplicate records

Useful for identifying accidental duplicate uploads.

---

# Validation Errors

Recommended Screenshot:

```
docs/images/errors.png
```

Purpose:

Lists invoices that failed validation.

Examples:

- Invalid GSTIN
- Missing Invoice Number
- Negative Amounts
- Invalid Dates

Allows users to correct data before reconciliation.

---

# Suggested Repository Structure

```
docs/
├── architecture.md
├── workflow.md
├── benchmarks.md
├── screenshots.md
├── faq.md
└── images/
    ├── dashboard.png
    ├── summary.png
    ├── reconciliation.png
    ├── supplier_only.png
    ├── purchase_only.png
    ├── duplicates.png
    └── errors.png
```

---

# How to Capture Screenshots

1. Run the reconciliation pipeline.

2. Open the generated report:

```
reports/Mismatch_Report.xlsx
```

3. Open each worksheet.

4. Capture high-resolution screenshots.

5. Save them into:

```
docs/images/
```

Recommended image format:

- PNG

Recommended width:

- 1600 pixels or larger

---

# Future Improvements

Possible additions include:

- Animated GIF walkthrough
- PDF report samples
- Interactive screenshots
- Dark-mode documentation
- Example reports for different reconciliation scenarios
