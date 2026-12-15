"""
Handle Error responses from the Paubox API.
"""
def handle_error(error):
    """
    Print Response error from Paubox API and return error.
    """
    print(error.response.text)
    try:
        body = error.response.json()
    except ValueError:
        body = None
    if not isinstance(body, dict):
        body = {}
    errors = body.get("errors")
    first = errors[0] if isinstance(errors, list) and errors and isinstance(errors[0], dict) else {}
    error.name = _text(body.get("name")) or _text(first.get("title"))
    error.message = _text(body.get("message")) or _text(first.get("details")) or _text(first.get("title"))
    error.title = _text(first.get("title"))
    error.details = _text(first.get("details"))
    error.code = first.get("code", body.get("statusCode"))
    return error


def _text(value):
    return value if isinstance(value, str) and value else None
