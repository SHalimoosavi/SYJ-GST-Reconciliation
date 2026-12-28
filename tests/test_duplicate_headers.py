from core.header_validator import validate_headers


def test_duplicate_alias_is_invalid():
    result = validate_headers(["GSTIN", "GST No"])
    assert result.duplicate_columns == ["gstin"]

def test_loader_rejects_duplicate_headers(tmp_path):
    from openpyxl import Workbook
    import pytest
    from core.loader import load_workbook
    book = Workbook()
    book.active.append(["GSTIN", "GST No", "Invoice Number", "Invoice Date",
                        "Taxable Value", "CGST", "SGST", "IGST", "CESS", "Total Amount"])
    path = tmp_path / "duplicate.xlsx"
    book.save(path)
    book.close()
    with pytest.raises(ValueError, match="Duplicate columns"):
        load_workbook(path)
