import pytest

from fde_practice.postcode_normaliser import normalise_postcode


@pytest.mark.parametrize(
    ("raw", "expected"),
    # The parameter names, in order, like the method parameters of a [Theory].

    [
        ("nr1 3ab", "NR1 3AB"),
        ("  SW1A1AA ", "SW1A 1AA"),
        ("m1  1ae", "M1 1AE"),
        ("ec1a 1bb", "EC1A 1BB"),
        ("NR13AB", "NR1 3AB"),
        ("12345", None),
        ("NR1 3A", None),
        ("NR1 3A1", None),
        ("NR1-3AB", None),
        ("1R1 3AB", None),
        ("-R13AB", None),
        ("", None),
    ],
    # The data rows. Each tuple is one [InlineData("nr1 3ab", "NR1 3AB")].
)

def test_normalise_postcode(raw: str, expected: str | None):
    # pytest calls this once per row, passing each tuple's values as raw and expected.
    assert normalise_postcode(raw) == expected
    
    
@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("nr1 3ab", "NR1 3AB"),
        ("  SW1A1AA ", "SW1A 1AA"),
        ("m1  1ae", "M1 1AE"),
    ],
)
def test_valid_postcodes_are_normalised(raw: str, expected: str):
    # Only valid inputs here, so `expected` is always a string.
    assert normalise_postcode(raw) == expected


@pytest.mark.parametrize(
    "raw",
    # Only ONE parameter this time, so a plain string is enough (no tuple of names).
    ["12345", "NR1 3A", "NR1 3A1", "NR1-3AB", "1R1 3AB", "-R13AB", ""],
    # A plain list of single values, without tuples.
)
def test_invalid_postcodes_return_none(raw: str):
    # Every row expects None, so there's no `expected` column to repeat.
    assert normalise_postcode(raw) is None
    # `is None` is the idiomatic way to check for None.