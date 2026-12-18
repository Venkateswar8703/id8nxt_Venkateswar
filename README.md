# Groundedness Checker

A support bot can quote almost an entire refund policy correctly while changing a deadline. This small Python project flags those discrepancies and shows the reference passage a reviewer should inspect. It runs locally using the standard library. No API key, model or network connection is required at runtime.

## Quick start

From the project directory with Python 3.11 or newer, run all three refund examples or supply both inputs.

```sh
python main.py
python main.py --reference "Returns are free." --answer "Returns are not free."
```

## Web demo

Vercel serves the WSGI callable `main:app`. To preview locally, run the following command and open http://localhost:8000.

```sh
python -c "from wsgiref.simple_server import make_server; from main import app; make_server('127.0.0.1', 8000, app).serve_forever()"
```

The form sends both fields to the server. Use sample or public text for hosted demos.

## Installation and tests

Only the tests require pytest. On Windows PowerShell use a virtual environment without activating it.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
```

On macOS or Linux use `.venv/bin/python` for the last two commands. Tests cover the three examples, range formatting, units, negation, partial overlap, unrelated text, multiple passages and invalid inputs.

## Example output

```text
Case 2
Answer: Customers can request a refund within 60 days of purchase.
Overall: NOT_SUPPORTED
  Claim: Customers can request a refund within 60 days of purchase
  Verdict: NOT_SUPPORTED (keyword coverage 100%)
  Evidence: Customers can request a refund within 30 days of purchase
  Explanation: A claimed number or range is missing from this passage.
```

The score measures keyword coverage, **not the probability that a claim is true**. Numbers are checked separately. Evidence is the selected reference excerpt and can expose a conflict. A weak match gives no evidence.

## Python API

```python
from groundedness import check_groundedness

report = check_groundedness("Delivery takes 3 days.", "Delivery takes 4 days.")
print(report["verdict"])
for item in report["claims"]:
    print(item["claim"], item["verdict"], item["score"])
    print(item["evidence"], item["explanation"])
```

The function returns ordinary dictionaries described by TypedDict. Scores range from 0 to 1. Non-string inputs raise TypeError. Blank inputs or inputs without word characters raise ValueError.

## How it works

1. **Split** both texts at sentence punctuation, semicolons, newlines and comma-led conjunctions such as “, and”. Preserve decimal points. The mixed example separates the refund window from the processing guarantee.
2. **Extract features** by folding case, removing common grammatical words, normalizing selected plural units and collecting unique keywords, numeric values or ranges, and a negation flag.
3. **Compare** every claim with each passage. Divide the number of shared keywords by the number of distinct claim keywords. This lets a short claim match a longer policy. Require at least 50% coverage and a shared word other than a unit. This threshold is a heuristic.
4. **Check details** against that same passage. Missing claimed numbers, ranges or recognized units, or a different negation flag, give NOT_SUPPORTED. Otherwise full coverage gives SUPPORTED and incomplete coverage gives PARTIALLY_SUPPORTED.
5. **Select evidence** by preferring supported matches, then partial matches, then unsupported matches. Break ties by coverage rounded to three decimals, then document order. The answer inherits a unanimous verdict. Mixed verdicts give PARTIALLY_SUPPORTED.

## Limitations and future work

Keyword matching cannot verify meaning. “Customers pay merchants” and “Merchants pay customers” have identical word sets. A missing restriction like “after approval” may go unnoticed. Numbers and units are independent sets, so swapped deadlines can pass. The checker can miss paraphrases, split abbreviations incorrectly and overlook contradictions elsewhere in the document. It checks one passage at a time.

A next iteration could bind each value to its unit and action, flag conflicting passages, and measure precision and recall on labeled support answers before adjusting the overlap threshold.
