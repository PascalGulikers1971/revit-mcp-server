"""Compatibility shim for the pyrevit.routes API used by this project."""


def make_response(data=None, status=200, **kwargs):
    """Return a dict shaped like a pyRevit response payload.

    The project mostly treats the payload as plain JSON/YAML in tests and on the
    Revit side, so returning a dict with the data merged in and a string status is
    enough to keep behavior predictable without a full pyRevit runtime.
    """
    payload = {} if data is None else dict(data)
    payload["status"] = "success" if status < 400 else "error"
    return payload
