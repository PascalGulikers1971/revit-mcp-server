"""Compatibility wrapper for the repository's Revit utility helpers.

This module provides the top-level `utils` import path expected by the pyRevit
codebase while still working in a standard Python test environment.
"""

from revit_mcp.utils import *  # noqa: F401,F403
