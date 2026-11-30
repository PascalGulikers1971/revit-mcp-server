import asyncio

from tools.model_tools import register_model_tools


class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def tool(self):
        def register(function):
            self.tools[function.__name__] = function
            return function

        return register


def test_compare_open_model_levels_formats_matches_differences_and_missing_levels():
    registry = ToolRegistry()
    calls = []

    async def revit_get(endpoint, ctx):
        calls.append((endpoint, ctx))
        return {
            "status": "success",
            "models": [{"name": "Model A"}, {"name": "Model B"}],
            "comparisons": [
                {
                    "name": "B1",
                    "elevations_mm": [-1400, -1400],
                    "present_in": ["Model A", "Model B"],
                    "status": "match",
                    "height_difference_mm": 0,
                },
                {
                    "name": "Dak",
                    "elevations_mm": [7000, 6000],
                    "present_in": ["Model A", "Model B"],
                    "status": "mismatch",
                    "height_difference_mm": 1000,
                },
                {
                    "name": "Pile Depth",
                    "elevations_mm": [None, -22200],
                    "present_in": ["Model B"],
                    "status": "missing",
                    "height_difference_mm": None,
                },
            ],
        }

    register_model_tools(registry, revit_get)

    result = asyncio.run(registry.tools["compare_open_model_levels"]())

    assert calls == [("/compare_open_model_levels/", None)]
    assert "| B1 | -1.400 mm | -1.400 mm | GELIJK |" in result
    assert "| Dak | 7.000 mm | 6.000 mm | HOOGTEVERSCHIL: 1.000 mm |" in result
    assert "| Pile Depth | — | -22.200 mm | ALLEEN IN Model B |" in result
