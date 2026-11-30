# -*- coding: UTF-8 -*-
"""
Revit MCP Extension Startup
Registers all MCP routes and initializes the API
"""

import logging
import os
import sys

logger = logging.getLogger(__name__)

# Keep the pyRevit extension root small; load the shared route modules from the
# repository without making pyRevit scan the repository, its .git, or .venv.
repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
module_dir = os.path.join(repo_root, "revit_mcp")
for path in (repo_root, module_dir):
    if path not in sys.path:
        sys.path.insert(0, path)

from pyrevit import routes

api = routes.API("revit_mcp")


def register_routes():
    """Register all MCP route modules"""
    try:
        from revit_mcp.status import register_status_routes
        register_status_routes(api)

        from revit_mcp.model_info import register_model_info_routes
        register_model_info_routes(api)

        from revit_mcp.views import register_views_routes
        register_views_routes(api)

        from revit_mcp.placement import register_placement_routes
        register_placement_routes(api)

        from revit_mcp.colors import register_color_routes
        register_color_routes(api)

        from revit_mcp.code_execution import register_code_execution_routes
        register_code_execution_routes(api)

        from revit_mcp.building import register_building_routes
        register_building_routes(api)

        from revit_mcp.editing import register_editing_routes
        register_editing_routes(api)

        from revit_mcp.structure import register_structure_routes
        register_structure_routes(api)

        from revit_mcp.annotation import register_annotation_routes
        register_annotation_routes(api)

        from revit_mcp.analysis import register_analysis_routes
        register_analysis_routes(api)

        from revit_mcp.documentation import register_documentation_routes
        register_documentation_routes(api)

        from revit_mcp.revisions import register_revision_routes
        register_revision_routes(api)

        from revit_mcp.rooms import register_room_routes
        register_room_routes(api)

        from revit_mcp.view_management import register_view_management_routes
        register_view_management_routes(api)

        from revit_mcp.tags import register_tag_routes
        register_tag_routes(api)

        from revit_mcp.transforms import register_transform_routes
        register_transform_routes(api)

        from revit_mcp.mep import register_mep_routes
        register_mep_routes(api)

        from revit_mcp.parameters import register_parameter_routes
        register_parameter_routes(api)

        from revit_mcp.interop import register_interop_routes
        register_interop_routes(api)

        from revit_mcp.detail import register_detail_routes
        register_detail_routes(api)

        from revit_mcp.clash import register_clash_routes
        register_clash_routes(api)

        from revit_mcp.document import register_document_routes
        register_document_routes(api)

        logger.info("All MCP routes registered successfully")

    except Exception as e:
        logger.error("Failed to register MCP routes: %s", str(e))
        raise


register_routes()
