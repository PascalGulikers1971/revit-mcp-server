import asyncio

from revit_mcp.documentation import normalize_category_name
from tools.documentation_tools import register_documentation_tools


class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def tool(self):
        def register(function):
            self.tools[function.__name__] = function
            return function

        return register


def test_create_schedule_forwards_all_fields_and_activation_options():
    registry = ToolRegistry()
    calls = []

    async def revit_post(endpoint, data, ctx):
        calls.append((endpoint, data, ctx))
        return {"status": "success", "message": "ok"}

    register_documentation_tools(registry, None, revit_post)

    result = asyncio.run(
        registry.tools["create_schedule"](
            category="OST_Levels",
            schedule_name="All Levels",
            include_all_fields=True,
            activate=True,
        )
    )

    assert result == "ok"
    assert calls == [
        (
            "/create_schedule/",
            {
                "category": "OST_Levels",
                "fields": None,
                "schedule_name": "All Levels",
                "include_all_fields": True,
                "activate": True,
            },
            None,
        )
    ]


def test_normalize_category_name_accepts_human_readable_names():
    assert normalize_category_name("levels") == "OST_Levels"
    assert normalize_category_name("level") == "OST_Levels"
    assert normalize_category_name("ost_levels") == "OST_Levels"
    assert normalize_category_name("OST_Levels") == "OST_Levels"
    assert normalize_category_name("walls") == "OST_Walls"


def test_create_schedule_accepts_single_field_strings():
    registry = ToolRegistry()
    calls = []

    async def revit_post(endpoint, data, ctx):
        calls.append((endpoint, data, ctx))
        return {"status": "success", "message": "ok"}

    register_documentation_tools(registry, None, revit_post)

    result = asyncio.run(
        registry.tools["create_schedule"](
            category="levels",
            fields="Level",
            schedule_name="All Levels",
            activate=True,
        )
    )

    assert result == "ok"
    assert calls == [
        (
            "/create_schedule/",
            {
                "category": "levels",
                "fields": "Level",
                "schedule_name": "All Levels",
                "include_all_fields": False,
                "activate": True,
            },
            None,
        )
    ]
