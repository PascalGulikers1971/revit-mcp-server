import pytest

from revit_mcp.revision_utils import validate_revision_date


def test_validate_revision_date_accepts_day_month_year():
    assert validate_revision_date("29-09-2026") == "29-09-2026"


@pytest.mark.parametrize("value", ["2026-09-29", "31-02-2026", "", None, 20260929])
def test_validate_revision_date_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        validate_revision_date(value)
