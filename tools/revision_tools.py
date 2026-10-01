# -*- coding: utf-8 -*-
"""MCP tools for reviewing and creating Revit revisions."""

from mcp.server.fastmcp import Context
from .utils import format_response


def register_revision_tools(mcp, revit_get, revit_post):
    """Register revision-management tools."""

    @mcp.tool()
    async def list_revisions(ctx: Context = None) -> str:
        """List revisions in the active Revit model with dates, descriptions,
        issued state, and sheets where each revision appears."""
        response = await revit_get("/revisions/", ctx)
        return format_response(response)

    @mcp.tool()
    async def add_revision(
        description: str,
        revision_date: str,
        sheet_numbers: list[str] = None,
        ctx: Context = None,
    ) -> str:
        """Create a revision in the active Revit model and optionally assign it
        to sheets using their sheet numbers.

        Args:
            description: Revision description shown in the Revit revision schedule.
            revision_date: Revision date in dd-MM-yyyy format.
            sheet_numbers: Optional sheet numbers to show the revision on, e.g.
                ["1000", "2000"]. Omit to create it without assigning sheets.
        """
        response = await revit_post(
            "/add_revision/",
            {
                "description": description,
                "revision_date": revision_date,
                "sheet_numbers": sheet_numbers or [],
            },
            ctx,
        )
        return format_response(response)
