from pathlib import Path
import pytest
from core.pipeline import run_reconciliation


def test_existing_report_requires_explicit_overwrite(tmp_path):
    output = tmp_path / "report.xlsx"
    output.write_bytes(b"original")
    supplier = Path("samples/supplier_sample.xlsx")
    purchase = Path("samples/purchase_sample.xlsx")
    with pytest.raises(FileExistsError):
        run_reconciliation(supplier, purchase, output_file=output)
    assert output.read_bytes() == b"original"
    run_reconciliation(supplier, purchase, output_file=output, overwrite=True)
    assert output.read_bytes() != b"original"
