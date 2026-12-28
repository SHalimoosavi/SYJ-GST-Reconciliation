from datetime import date
import pytest
from core.exceptions import ValidationError
from utils.dates import parse_invoice_date


def test_indian_date_order():
    assert parse_invoice_date("03/04/2026") == date(2026, 4, 3)
    assert parse_invoice_date("2026-04-03") == date(2026, 4, 3)


@pytest.mark.parametrize("value", ["04/23/2026", "April 2026", "2026", "31/02/2026"])
def test_unsupported_dates_rejected(value):
    with pytest.raises(ValidationError):
        parse_invoice_date(value)
