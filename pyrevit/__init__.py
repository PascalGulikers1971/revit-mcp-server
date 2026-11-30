"""Minimal compatibility layer for environments without pyRevit.

This project's test suite imports modules that expect the pyRevit runtime to be
available, but the CI environment is plain Python. These lightweight shims keep
those imports working without changing the real Revit runtime behavior when the
full pyRevit package is installed.
"""

from . import routes, revit, DB  # noqa: F401
