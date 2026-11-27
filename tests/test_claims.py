from decimal import Decimal

from fde_practice.claims import summarise_claims


def test_only_approved_and_paid_claims_are_summarised_per_policy():
    # Arrange
    claims = [
        {"policy_id": "P1", "amount": "1200.50", "status": "approved"},
        {"policy_id": "P2", "amount": "300.00", "status": "rejected"},
        {"policy_id": "P1", "amount": "250.00", "status": "Paid"},
        {"policy_id": "P3", "amount": "75.25", "status": "pending"},
        {"policy_id": "P2", "amount": "980.00", "status": "approved"},
    ]
    
    # Act
    result = summarise_claims(claims)
    
    # Assert
    assert result == {
        "P1": {"total": Decimal("1450.50"), "count": 2, "largest": Decimal("1200.50")},
        "P2": {"count": 1, "largest": Decimal("980.00"), "total": Decimal("980.00")}
        }     
    
def test_empty_claims_returns_empty_dict():
    assert summarise_claims([]) == {}    
    
