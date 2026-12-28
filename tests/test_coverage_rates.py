from core.calculator import calculate_statistics
from core.matcher import MatchResult
from models.reconciliation_result import ReconciliationResult


def test_source_coverage_is_not_pair_accuracy():
    from models.invoice import Invoice
    from types import SimpleNamespace
    invoice = Invoice()
    matches = MatchResult(matched=[(invoice, invoice)], supplier_only=[invoice],
                          purchase_only=[invoice, invoice])
    stats = calculate_statistics(matches, [SimpleNamespace(is_match=True)])
    assert stats.match_percentage == 100
    assert stats.supplier_match_rate == 50
    assert stats.purchase_match_rate == 33.33
