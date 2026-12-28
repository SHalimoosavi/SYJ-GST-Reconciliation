from core.header_validator import validate_headers


def test_duplicate_alias_is_invalid():
    result = validate_headers(["GSTIN", "GST No"])
    assert not result.is_valid
    assert result.duplicate_columns == ["gstin"]
