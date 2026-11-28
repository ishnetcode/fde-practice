from datetime import date
from decimal import Decimal

from fde_practice.policy_parser import parse_policy_lines


def test_polucy_parser():
    # arrange
    text = """policy_id|holder|premium|start_date
    P1 | Jane Smith | 450.00 | 15/09/2026
    P2|John Doe|abc|01/10/2026

    P3 | Ann Lee | 300.50 | 31/02/2026
    P4 | Raj Patel | 120.00
    P5|Tom Hill|-10|01/12/2026
    P6 | Mia Wong | 99.99 | 05/01/2027"""
    
    #act
    records, errors = parse_policy_lines(text)
    
    # assert
    assert records == [
        {"policy_id": "P1", "holder": "Jane Smith", "premium": Decimal("450.00"), "start_date": date(2026, 9, 15)},
        {"policy_id": "P6", "holder": "Mia Wong",   "premium": Decimal("99.99"),  "start_date": date(2027, 1, 5)},
    ]
    
    assert errors == [
  "line 3: invalid premium",       # "abc" isn't a number
  "line 5: invalid start date",    # 31 February doesn't exist
  "line 6: expected 4 fields",     # only 3 fields
  "line 7: invalid premium",       # -10 isn't greater than 0
]
    