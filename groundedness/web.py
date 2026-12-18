"""Small WSGI front end for the same checker used by the CLI."""

from html import escape
from urllib.parse import parse_qs

from examples.sample_cases import CASES
from .checker import check_groundedness, split


def results(reference: str, answer: str) -> str:
    if len(reference) > 5000 or len(answer) > 2000:
        raise ValueError("Use up to 5,000 reference characters and 2,000 answer characters.")
    if len(split(reference)) > 100 or len(split(answer)) > 30:
        raise ValueError("Use up to 100 policy statements and 30 claims.")
    report = check_groundedness(reference, answer)
    output = f"<h2>Overall · {report['verdict']}</h2>"
    for item in report["claims"]:
        output += f"""<article><strong>{item['verdict']}</strong>
        <p>{escape(item['claim'])}</p>
        <blockquote>{escape(item['evidence'] or 'No matching passage')}</blockquote>
        {escape(item['explanation'])} <small>Keyword coverage {item['score']:.0%}</small>
        </article>"""
    return output


def application(environ, start_response):
    reference, answer = CASES[2]
    status, output = "200 OK", ""
    if environ["REQUEST_METHOD"] == "POST":
        try:
            size = int(environ.get("CONTENT_LENGTH") or 0)
            if not 0 < size <= 85000:
                raise ValueError("Invalid form size.")
            fields = parse_qs(environ["wsgi.input"].read(size).decode(), max_num_fields=2)
            reference = fields.get("reference", [""])[0]
            answer = fields.get("answer", [""])[0]
            output = results(reference, answer)
        except ValueError as error:
            status, output = "400 Bad Request", f"<p>{escape(str(error))}</p>"

    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Groundedness Checker</title>
    <style>
    body{{margin:6vh auto;padding:0 5%;max-width:740px;background:#f4f7f6;
          color:#163337;font:16px/1.5 system-ui;overflow-wrap:anywhere}}
    h1{{letter-spacing:-.04em;margin-bottom:0}}
    label,strong,small{{display:block;font-weight:600;color:#09675e;margin-top:1em}}
    textarea,article{{background:white;border:1px solid #bfd2ce;border-radius:10px;
        width:100%;box-sizing:border-box;font:inherit;padding:16px;margin-top:6px}}
    button{{background:#08675e;color:white;border:none;border-radius:8px;
        padding:12px 20px;font:inherit;cursor:pointer;margin-top:12px}}
    blockquote{{margin:0 0 16px;padding-left:14px;border-left:3px solid #84bdb4}}
    </style><main><h1>Groundedness Checker</h1>
    Compare each claim with a policy using keyword and number checks.
    <form method="post" action="/#results">
    <label>Reference policy<textarea name="reference" rows="4" maxlength="5000" required>{escape(reference)}</textarea></label>
    <label>Generated answer<textarea name="answer" rows="4" maxlength="2000" required>{escape(answer)}</textarea></label>
    <button>Check claims</button></form><section id="results">{output}</section></main></html>"""
    body = page.encode()
    start_response(status, [("Content-Type", "text/html; charset=utf-8"),
                            ("Cache-Control", "no-store"), ("Content-Length", str(len(body)))])
    return [body]
