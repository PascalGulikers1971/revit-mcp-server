"""Small, Revit-independent helpers for revision inputs."""

from datetime import datetime

try:
    STRING_TYPES = (basestring,)
except NameError:
    STRING_TYPES = (str,)


def validate_revision_date(revision_date):
    """Validate a Revit revision date supplied as dd-MM-yyyy."""
    if not isinstance(revision_date, STRING_TYPES):
        raise ValueError("revision_date must use dd-MM-yyyy format")
    try:
        datetime.strptime(revision_date, "%d-%m-%Y")
    except ValueError:
        raise ValueError("revision_date must be a valid date in dd-MM-yyyy format")
    return revision_date
