# -*- coding: utf-8 -*-
"""Model structure and hierarchy tools"""

from mcp.server.fastmcp import Context
from .utils import format_response


def register_model_tools(mcp, revit_get):
    """Register model structure tools"""

    @mcp.tool()
    async def list_levels(ctx: Context = None) -> str:
        """Get a list of all levels in the current Revit model"""
        response = await revit_get("/list_levels/", ctx)
        return format_response(response)

    @mcp.tool()
    async def compare_open_model_levels(ctx: Context = None) -> str:
        """Compare level names and heights across all open Revit project models."""
        response = await revit_get("/compare_open_model_levels/", ctx)
        if not isinstance(response, dict) or response.get("error"):
            return format_response(response)

        models = response.get("models")
        comparisons = response.get("comparisons")
        if not isinstance(models, list) or not isinstance(comparisons, list):
            return "Error: Revit returned an invalid open-model level comparison"

        def format_mm(value):
            number = abs(int(value))
            formatted = format(number, ",").replace(",", ".")
            if int(value) < 0:
                formatted = "-" + formatted
            return "{} mm".format(formatted)

        def markdown_cell(value):
            return str(value).replace("|", "\\|").replace("\n", " ")

        model_names = [model["name"] for model in models]
        model_headers = [markdown_cell(name) for name in model_names]
        lines = [
            "=== LEVELVERGELIJKING OPEN REVIT-MODELLEN ===",
            "",
            "Modellen: {}".format(" | ".join(model_headers)),
            "",
            "| Level | {} | Status |".format(" | ".join(model_headers)),
            "| --- | {} | --- |".format(" | ".join("---" for _ in models)),
        ]
        for comparison in comparisons:
            cells = []
            for elevation in comparison["elevations_mm"]:
                cells.append(
                    format_mm(elevation) if elevation is not None else "—"
                )

            if comparison["status"] == "match":
                status = "GELIJK"
            elif comparison["status"] == "mismatch":
                status = "HOOGTEVERSCHIL: {}".format(
                    format_mm(comparison["height_difference_mm"])
                )
            elif comparison["status"] == "missing":
                if len(comparison["present_in"]) == 1:
                    status = "ALLEEN IN {}".format(comparison["present_in"][0])
                else:
                    missing_from = [
                        name for name in model_names
                        if name not in comparison["present_in"]
                    ]
                    status = "ONTBREEKT IN {}".format(", ".join(missing_from))
            else:
                return "Error: Revit returned an unknown level comparison status"

            lines.append(
                "| {} | {} | {} |".format(
                    markdown_cell(comparison["name"]),
                    " | ".join(cells),
                    markdown_cell(status),
                )
            )

        if not comparisons:
            lines.append("| Geen levels gevonden | {} | — |".format(
                " | ".join("—" for _ in models)
            ))
        return "\n".join(lines)
