import pytest

from examples.sample_cases import CASES
from groundedness import check_groundedness


def test_supported():
    report = check_groundedness(*CASES[0])
    assert report["verdict"] == "SUPPORTED"
    assert report["claims"][0]["evidence"] == CASES[0][1].rstrip(".")


def test_changed_deadline():
    result = check_groundedness(*CASES[1])["claims"][0]
    assert result["score"] == 1
    assert result["verdict"] == "NOT_SUPPORTED"
    assert "30 days" in result["evidence"]


def test_mixed():
    report = check_groundedness(*CASES[2])
    assert report["verdict"] == "PARTIALLY_SUPPORTED"
    first, second = report["claims"]
    assert first["verdict"] == "SUPPORTED"
    assert second["verdict"] == "NOT_SUPPORTED"
    assert "24 hours" in second["claim"]
    assert "5–7" in second["evidence"]


@pytest.mark.parametrize("answer, expected", [
    ("Shipping takes 3-5 days.", "SUPPORTED"),
    ("Shipping takes 3-5 hours.", "NOT_SUPPORTED"),
    ("Shipping never takes 3-5 days.", "NOT_SUPPORTED"),
    ("Shipping takes 5 days.", "NOT_SUPPORTED"),
    ("Express shipping takes 3-5 days.", "PARTIALLY_SUPPORTED"),
    ("Returns are free.", "NOT_SUPPORTED"),
])
def test_shipping(answer, expected):
    assert check_groundedness("Shipping takes 3–5 days.", answer)["verdict"] == expected


def test_later_match():
    report = check_groundedness("Delivery costs 2.50 dollars. Delivery costs 4 dollars.",
                                "Delivery costs 4 dollars.")
    assert report["verdict"] == "SUPPORTED"


@pytest.mark.parametrize("bad, error", [("", ValueError), ("  ", ValueError), (None, TypeError)])
def test_invalid_input(bad, error):
    with pytest.raises(error):
        check_groundedness(bad, "Answer")
    with pytest.raises(error):
        check_groundedness("Reference", bad)
