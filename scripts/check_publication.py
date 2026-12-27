"""Verify the ComStar bibliographic record separately from IEEE page access."""

import json

DOI = "10.1109/TPDS.2026.3662253"
DOI_URL = f"https://doi.org/{DOI}"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"
IEEE_URL = "https://ieeexplore.ieee.org/document/11373407/"
TITLE = "ComStar: Compression-Aware Stream Query for Heterogeneous Hybrid Architecture"
BIBLIOGRAPHY = {
    "type": "journal-article",
    "title": [TITLE],
    "container-title": ["IEEE Transactions on Parallel and Distributed Systems"],
    "publisher": "Institute of Electrical and Electronics Engineers (IEEE)",
    "volume": "37",
    "issue": "4",
    "page": "948-965",
}


def _http_failure(source, code):
    if code in (404, 410):
        status = "broken"
    elif code in (401, 403, 451):
        status = "blocked"
    else:
        status = "retry"
    return status, f"{source} HTTP {code}"


def _record_error(body):
    data = json.loads(body)
    if data["status"] != "ok" or data["message-type"] != "work":
        return "unexpected Crossref response"
    record = data["message"]
    if str(record["DOI"]).casefold() != DOI.casefold():
        return "Crossref DOI mismatch"
    if str(record["URL"]).casefold() != DOI_URL.casefold():
        return "Crossref resolver URL mismatch"
    if record["resource"]["primary"]["URL"] != IEEE_URL:
        return "Crossref publisher URL mismatch"
    for field, expected in BIBLIOGRAPHY.items():
        if record[field] != expected:
            return f"Crossref {field} mismatch"
    if record["published"]["date-parts"][0][:2] != [2026, 4]:
        return "Crossref issue date mismatch"
    return None


def verify_comstar(send):
    """Use only these reviewed URLs. Never follow locations supplied by a response."""
    code, location, _, _ = send(DOI_URL, "GET")
    if code not in (301, 302, 303, 307, 308):
        if code == 200:
            return "broken", "DOI no longer redirects to IEEE"
        return _http_failure("DOI", code)
    if location != IEEE_URL:
        return "broken", "unexpected DOI redirect target"

    code, _, mime, body = send(CROSSREF_URL, "GET")
    if code != 200:
        return _http_failure("Crossref", code)
    if mime.partition(";")[0].strip().lower() != "application/json":
        return "retry", "expected Crossref JSON"
    try:
        mismatch = _record_error(body)
    except (ValueError, TypeError, KeyError, IndexError):
        return "retry", "incomplete Crossref metadata"
    if mismatch:
        return "broken", mismatch

    code, _, mime, body = send(IEEE_URL, "GET")
    if code not in (200, 202):
        return _http_failure("IEEE", code)
    if mime.partition(";")[0].strip().lower() != "text/html":
        return "retry", "unexpected IEEE content type"
    if code == 202:
        return (
            "ok",
            "DOI and Crossref metadata verified. IEEE returned HTTP 202. Publisher page restricted and not verified.",
        )
    if not body:
        return "retry", "empty IEEE response"
    return "ok", "DOI and Crossref metadata verified. IEEE returned HTTP 200."
