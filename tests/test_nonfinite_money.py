"""Regression tests for non-finite monetary values."""
from decimal import Decimal

import pytest

from core.exceptions import ValidationError
from utils.numbers import safe_decimal


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity", Decimal("NaN"), Decimal("Infinity")])
def test_nonfinite_money_rejected(value):
    with pytest.raises(ValidationError):
        safe_decimal(value)
