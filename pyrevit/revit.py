"""Compatibility shim for the pyrevit.revit API."""

# The production Revit runtime exposes these names, but the project only imports
# the module itself for attribute access in some code paths. For tests we simply
# provide the expected namespace shape.


class _Placeholder:
    pass


# Common names used throughout the repository.
ActiveUIDocument = _Placeholder()
ActiveProjectDocument = _Placeholder()
