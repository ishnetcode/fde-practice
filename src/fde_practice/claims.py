from decimal import Decimal

# [
#     {"policy_id": "P1", "amount": "1200.50", "status": "approved"},
#     {"policy_id": "P2", "amount": "300.00", "status": "rejected"},
#     ...
# ]

def summarise_claims(claims: list[dict[str, str]]) -> dict[str, dict]:
    # 1. Create an empty result dictionary.
    result = {}
    # 2. Loop over each claim in the list.
    for claim in claims:
        # 3.   Lowercase the claim's status. If it isn't "approved" or "paid", skip to the next claim.
        if claim["status"].lower() not in ("approved", "paid"):
            continue    
        # 4.   Convert the claim's amount from a string to a Decimal.
        amount = Decimal(claim["amount"])    
        # 5.   If this policy isn't in the result yet, add it with a starting summary:
        #        total 0, count 0, largest 0.
        policy_id =  claim["policy_id"]
        if policy_id not in result:
            result[policy_id] = {"total": Decimal(0), "count": 0, "largest": Decimal(0)}
        # 6.   Update that policy's summary: add the amount to total, add 1 to count,
        #        and if the amount is bigger than largest, replace largest.
        summary = result[policy_id]
        summary["total"] += amount
        summary["count"] += 1
        summary["largest"] = max(summary["largest"], amount)

    # 7. After the loop, return the result dictionary.
    return result
    
if __name__ == "__main__":
    claims = [
        {"policy_id": "P1", "amount": "1200.50", "status": "approved"},
        {"policy_id": "P2", "amount": "300.00", "status": "rejected"},
        {"policy_id": "P2", "amount": "300.00", "status": "approved"},
        {"policy_id": "P1", "amount": "1205.50", "status": "approved"},
        {"policy_id": "P1", "amount": "1202.50", "status": "approved"},
    ]
    
    print(summarise_claims(claims))