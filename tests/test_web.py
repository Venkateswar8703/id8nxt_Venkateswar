from io import BytesIO
from urllib.parse import urlencode

from examples.sample_cases import CASES
from main import app


def request(fields=None):
    data = urlencode(fields or {}).encode()
    env = {"REQUEST_METHOD": "POST" if fields else "GET", "CONTENT_LENGTH": str(len(data)),
           "wsgi.input": BytesIO(data)}
    statuses = []
    body = b"".join(app(env, lambda status, headers: statuses.append(status)))
    return statuses[0], body.decode()


def test_home():
    status, page = request()
    assert status == "200 OK" and "Check claims" in page


def test_form():
    reference, answer = CASES[2]
    status, page = request(dict(reference=reference, answer=answer))
    assert status == "200 OK" and "PARTIALLY_SUPPORTED" in page
    assert page.count("<article>") == 2


def test_invalid_form():
    status, page = request(dict(reference="<script>", answer=""))
    assert status.startswith("400") and "<script>" not in page
