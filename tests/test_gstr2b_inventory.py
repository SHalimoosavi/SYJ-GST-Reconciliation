import pytest
from core.gstr2b import inspect_gstr2b


def test_inventory_preserves_raw_and_flags_unsupported():
    payload = {"data": {"b2b": [{"ctin": "synthetic"}], "cdnr": [{"note": "synthetic"}]}}
    result = inspect_gstr2b(payload)
    assert result.documents == [{"table": "b2b", "raw": {"ctin": "synthetic"}}]
    assert result.unsupported_tables == ["cdnr"]
    assert result.verification == "unverified with real files"


@pytest.mark.parametrize("payload", [None, {}, {"data": []}, {"data": {"b2b": {}}}, {"data": {"b2b": [None]}}])
def test_invalid_envelope_rejected(payload):
    with pytest.raises(ValueError):
        inspect_gstr2b(payload)
