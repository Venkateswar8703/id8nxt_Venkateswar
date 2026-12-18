"""Deterministic lexical checks for short English policy statements."""

import re
from typing import TypedDict

SUPPORTED = "SUPPORTED"
PARTIAL = "PARTIALLY_SUPPORTED"
UNSUPPORTED = "NOT_SUPPORTED"

BOUNDARY = re.compile(r"(?<!\d)\.|\.(?!\d)|[!?;\n]+|,\s*(?:and|but|yet)\s+", re.I)
STOP = set("a an the of to for in on at is are was were be been can may do does did".split())
NEGATIVE = {"no", "not", "never", "cannot", "without"}
NUMBER = re.compile(r"\d+(?:\.\d+)?(?:\s*[-–—]\s*\d+(?:\.\d+)?)?")
UNITS = set("minute hour day week month year dollar percent".split())


class Result(TypedDict):
    claim: str
    verdict: str
    evidence: str | None
    score: float
    explanation: str


class Report(TypedDict):
    verdict: str
    claims: list[Result]


def split(text: str) -> list[str]:
    if not isinstance(text, str):
        raise TypeError("Reference and answer must be strings.")
    parts = [part.strip() for part in BOUNDARY.split(text) if re.search(r"\w", part)]
    if not parts:
        raise ValueError("Reference and answer must each contain text.")
    return parts


def features(text: str) -> tuple[set[str], set[str], bool]:
    text = text.casefold().replace("’", "'").replace("n't", " not")
    numbers = {re.sub(r"\s+", "", n).replace("–", "-").replace("—", "-")
               for n in NUMBER.findall(text)}
    words = set(re.findall(r"[^\W\d_]+", text))
    words = {w[:-1] if w.endswith("s") and w[:-1] in UNITS else w for w in words}
    if "%" in text:
        words.add("percent")
    return words - STOP - NEGATIVE, numbers, bool(words & NEGATIVE)


def compare(claim: str, source: str) -> Result:
    words, numbers, negative = features(claim)
    other, values, negated = features(source)
    common = words & other
    score = len(common) / len(words) if words else 0
    verdict = UNSUPPORTED
    evidence: str | None = source
    if score < 0.5 or not common - UNITS:
        reason = "Too few shared topic words."
        evidence = None
    elif not numbers <= values:
        reason = "A claimed number or range is missing from this passage."
    elif (words & UNITS) - other:
        reason = "A claimed unit is missing from this passage."
    elif negative != negated:
        reason = "Negation differs between the claim and passage."
    elif score == 1:
        verdict = SUPPORTED
        reason = "All claim keywords match and the detail checks pass."
    else:
        verdict = PARTIAL
        reason = "Missing keywords include " + ", ".join(sorted(words - other)[:4]) + "."
    return Result(claim=claim, verdict=verdict, evidence=evidence,
                  score=round(score, 3), explanation=reason)


def check_groundedness(reference_text: str, answer_text: str) -> Report:
    """Return the best match per claim and a summary for the answer."""
    sources = split(reference_text)
    results = []
    rank = {SUPPORTED: 2, PARTIAL: 1, UNSUPPORTED: 0}
    for claim in split(answer_text):
        candidates = (compare(claim, source) for source in sources)
        # Prefer compatible evidence over a similar sentence with a conflicting value.
        best = max(candidates, key=lambda r: (rank[r["verdict"]], r["score"]))
        results.append(best)
    verdicts = {result["verdict"] for result in results}
    return Report(verdict=next(iter(verdicts)) if len(verdicts) == 1 else PARTIAL,
                  claims=results)
