from datetime import date

import anthropic
from dotenv import load_dotenv

from claim_emails import CASES
# The cases file in the same folder (the script's folder is on the import path).

from fde_practice.llm.claim_extractor import ExtractionError, extract_claim

TODAY = date(2026, 12, 4)
# A FIXED "today", so the expected dates stay correct whenever you run it.
# The same reason extract_claim takes `today` as a parameter.

FIELDS = ["policy_number", "claimant_name", "incident_date", "incident_type", "anyone_injured"]


def main() -> None:
    load_dotenv()
    client = anthropic.Anthropic()

    correct = {field: 0 for field in FIELDS}
    # A dict comprehension: {"policy_number": 0, "claimant_name": 0, ...}
    # A running score per field.

    for number, case in enumerate(CASES, start=1):
        try:
            result = extract_claim(client, case["email"], TODAY)
        except ExtractionError as error:
            print(f"case {number}: extraction failed: {error}")
            continue
        # A failed extraction scores zero for every field, but doesn't stop the run.

        for field in FIELDS:
            actual = getattr(result, field)
            # Read an attribute by NAME, held in a string: getattr(result, "policy_number")
            # is result.policy_number. Like reflection with GetProperty(name).GetValue(obj) in C#.

            expected = case["expected"][field]

            if actual == expected:
                correct[field] += 1
            else:
                print(f"case {number} {field}: expected {expected!r}, got {actual!r}")
                # !r prints the repr: quotes around strings, so "" vs None is visible.
                # Every mismatch is listed, so you can check whether the MODEL or the
                # EXPECTED value is wrong.

    print()
    for field in FIELDS:
        print(f"{field:<16} {correct[field]}/{len(CASES)}")
        # :<16 pads the name to 16 characters, so the scores line up in a column.


if __name__ == "__main__":
    main()