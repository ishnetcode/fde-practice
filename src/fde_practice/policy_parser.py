from datetime import datetime
from decimal import Decimal, InvalidOperation


def parse_policy_lines(text: str) -> tuple[list[dict], list[str]]:
    # create an empty list of dictionary for valid policies & a list of string for errors
    policies: list[dict] = []
    errors: list[str] = []
    # create a list of string and add all the rows by spliting \n  and skip line1 & blank line
    split_lines = text.splitlines()
    counter = 0
    # print(list(enumerate(split_lines, start=1)))
    # for line in split_lines:
    #     counter += 1
    # above 2 lines were replaced by following enumerate line
    for counter, line in enumerate(split_lines, start=1):
        if counter == 1:
            continue
        if not line.strip():
            continue

        fields = [field.strip() for field in line.split("|")]

        if len(fields) != 4:
            errors.append(f"line {counter}: expected 4 fields")
            continue
        policy_id, holder, premium_text, date_text = fields

        try:
            premium = Decimal(premium_text)
        except InvalidOperation:
            errors.append(f"line {counter}: invalid premium")
            continue

        if premium <= 0:
            errors.append(f"line {counter}: invalid premium")
            continue

        try:
            start_date = datetime.strptime(date_text, "%d/%m/%Y").date()
        except ValueError:
            errors.append(f"line {counter}: invalid start date")
            continue

        policies.append(
            {
                "policy_id": policy_id,
                "holder": holder,
                "premium": premium,
                "start_date": start_date,
            }
        )

    return (policies, errors)

    # read each row and split by | and the count should be 4, if not 4 then add an invalid row error message in  list[str]
    # if its 4 then strip spaces around each field and tryparse each value in given sequence i.e. string, string, premium > 0, date
    # if parsed properly then add it to the list
    # for any parsing error add it to the error list i.e ln12 start_date is invalid
    # report only the first error per line, then move to the next line
    # return both dictionary & error list


if __name__ == "__main__":
    text = """policy_id|holder|premium|start_date
    P1 | Jane Smith | 450.00 | 15/09/2026
    P2|John Doe|abc|01/10/2026

    P3 | Ann Lee | 300.50 | 31/02/2026
    P4 | Raj Patel | 120.00
    P5|Tom Hill|-10|01/12/2026
    P6 | Mia Wong | 99.99 | 05/01/2027"""

    records, errors = parse_policy_lines(text)
    print(records)
    print(errors)
