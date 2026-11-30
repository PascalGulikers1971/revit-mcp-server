/* Tool catalog for revit-mcp-server, transcribed from tools/*.py in this repository.
   g group · n tool name · s scope (READ/WRITE) · m registering module · d documented in README · t description */
(function () {
  var TOOLS = [
    /* ---- Create ---- */
    { g: 'Create', n: 'create_level', s: 'WRITE', m: 'building_tools.py', d: 1, t: 'Create levels with elevations in mm.' },
    { g: 'Create', n: 'create_line_based_element', s: 'WRITE', m: 'building_tools.py', d: 1, t: 'Walls and beams between two points.' },
    { g: 'Create', n: 'create_surface_based_element', s: 'WRITE', m: 'building_tools.py', d: 1, t: 'Floors and roofs from a boundary loop.' },
    { g: 'Create', n: 'create_structural_framing', s: 'WRITE', m: 'structure_tools.py', d: 1, t: 'Structural beams and framing members.' },
    { g: 'Create', n: 'create_grid', s: 'WRITE', m: 'structure_tools.py', d: 1, t: 'Column grid lines at a spacing.' },
    { g: 'Create', n: 'place_family', s: 'WRITE', m: 'family_tools.py', d: 1, t: 'Place a family instance at a point.' },
    { g: 'Create', n: 'create_room', s: 'WRITE', m: 'room_tools.py', d: 1, t: 'Rooms at specified levels.' },
    { g: 'Create', n: 'create_room_separation', s: 'WRITE', m: 'room_tools.py', d: 1, t: 'Room separation boundary lines.' },
    { g: 'Create', n: 'create_duct', s: 'WRITE', m: 'mep_tools.py', d: 1, t: 'Duct between two points (MEP).' },
    { g: 'Create', n: 'create_pipe', s: 'WRITE', m: 'mep_tools.py', d: 1, t: 'Pipe between two points (MEP).' },
    { g: 'Create', n: 'create_mep_system', s: 'WRITE', m: 'mep_tools.py', d: 1, t: 'Mechanical or piping system.' },
    { g: 'Create', n: 'create_sheet', s: 'WRITE', m: 'documentation_tools.py', d: 1, t: 'New drawing sheets.' },
    { g: 'Create', n: 'create_schedule', s: 'WRITE', m: 'documentation_tools.py', d: 1, t: 'Schedule with custom or all fields.' },
    { g: 'Create', n: 'create_detail_line', s: 'WRITE', m: 'detail_tools.py', d: 1, t: 'View-specific detail lines.' },
    { g: 'Create', n: 'create_view', s: 'WRITE', m: 'view_management_tools.py', d: 1, t: 'Plans, sections, elevations, 3D views.' },

    /* ---- Query ---- */
    { g: 'Query', n: 'get_revit_status', s: 'READ', m: 'status_tools.py', d: 1, t: 'Routes API active, model healthy.' },
    { g: 'Query', n: 'get_revit_model_info', s: 'READ', m: 'status_tools.py', d: 1, t: 'Model title, path and units.' },
    { g: 'Query', n: 'list_levels', s: 'READ', m: 'model_tools.py', d: 1, t: 'All levels with elevations.' },
    { g: 'Query', n: 'compare_open_model_levels', s: 'READ', m: 'model_tools.py', d: 1, t: 'Level names and heights across open models.' },
    { g: 'Query', n: 'list_families', s: 'READ', m: 'family_tools.py', d: 1, t: 'Available family types.' },
    { g: 'Query', n: 'list_family_categories', s: 'READ', m: 'family_tools.py', d: 1, t: 'All family categories in the model.' },
    { g: 'Query', n: 'list_revit_views', s: 'READ', m: 'view_tools.py', d: 1, t: 'Every exportable view.' },
    { g: 'Query', n: 'get_revit_view', s: 'READ', m: 'view_tools.py', d: 1, t: 'Export one view as a PNG image.' },
    { g: 'Query', n: 'get_current_view_info', s: 'READ', m: 'view_tools.py', d: 1, t: 'Active view details.' },
    { g: 'Query', n: 'get_current_view_elements', s: 'READ', m: 'view_tools.py', d: 1, t: 'Elements visible in the active view.' },
    { g: 'Query', n: 'get_levels_in_active_view', s: 'READ', m: 'view_tools.py', d: 0, t: 'Levels present in the active view.' },
    { g: 'Query', n: 'get_selected_elements', s: 'READ', m: 'editing_tools.py', d: 1, t: 'Whatever is selected in Revit now.' },
    { g: 'Query', n: 'get_element_properties', s: 'READ', m: 'parameter_tools.py', d: 1, t: 'All parameters of one element.' },
    { g: 'Query', n: 'list_category_parameters', s: 'READ', m: 'colors_tools.py', d: 1, t: 'Parameter names for a category.' },
    { g: 'Query', n: 'select_all_grids', s: 'WRITE', m: 'structure_tools.py', d: 1, t: 'Select every grid in the model.' },

    /* ---- Modify ---- */
    { g: 'Modify', n: 'modify_element', s: 'WRITE', m: 'editing_tools.py', d: 1, t: 'Change parameter values on an element.' },
    { g: 'Modify', n: 'set_parameter', s: 'WRITE', m: 'parameter_tools.py', d: 1, t: 'Set one parameter on one element.' },
    { g: 'Modify', n: 'delete_elements', s: 'WRITE', m: 'editing_tools.py', d: 1, t: 'Delete elements by id.' },
    { g: 'Modify', n: 'transform_elements', s: 'WRITE', m: 'transform_tools.py', d: 1, t: 'Move, copy, rotate or mirror.' },
    { g: 'Modify', n: 'move_selected_to_ifc_workset', s: 'WRITE', m: 'editing_tools.py', d: 0, t: 'Push selection onto the IFC workset.' },
    { g: 'Modify', n: 'color_splash', s: 'WRITE', m: 'colors_tools.py', d: 1, t: 'Colour elements by parameter value.' },
    { g: 'Modify', n: 'clear_colors', s: 'WRITE', m: 'colors_tools.py', d: 1, t: 'Reset element overrides in a category.' },
    { g: 'Modify', n: 'tag_walls', s: 'WRITE', m: 'annotation_tools.py', d: 1, t: 'Tag every wall in the current view.' },
    { g: 'Modify', n: 'tag_elements', s: 'WRITE', m: 'tag_tools.py', d: 1, t: 'Tag specific elements.' },
    { g: 'Modify', n: 'set_active_view', s: 'WRITE', m: 'view_management_tools.py', d: 1, t: 'Switch the active view.' },

    /* ---- Analyze ---- */
    { g: 'Analyze', n: 'ai_element_filter', s: 'READ', m: 'analysis_tools.py', d: 1, t: 'Filter by category, type, view, bounds.' },
    { g: 'Analyze', n: 'analyze_model_statistics', s: 'READ', m: 'analysis_tools.py', d: 1, t: 'Element counts by category.' },
    { g: 'Analyze', n: 'get_material_quantities', s: 'READ', m: 'analysis_tools.py', d: 1, t: 'Material takeoff: areas and volumes.' },
    { g: 'Analyze', n: 'export_room_data', s: 'READ', m: 'analysis_tools.py', d: 1, t: 'Room area, volume, boundaries.' },
    { g: 'Analyze', n: 'check_clashes', s: 'READ', m: 'clash_tools.py', d: 1, t: 'Hard clashes between disciplines.' },
    { g: 'Analyze', n: 'list_revisions', s: 'READ', m: 'revision_tools.py', d: 1, t: 'Revisions and the sheets they sit on.' },

    /* ---- Document ---- */
    { g: 'Document', n: 'create_dimensions', s: 'WRITE', m: 'annotation_tools.py', d: 1, t: 'Dimension annotations.' },
    { g: 'Document', n: 'export_document', s: 'WRITE', m: 'documentation_tools.py', d: 1, t: 'Export views to PDF or image.' },
    { g: 'Document', n: 'add_revision', s: 'WRITE', m: 'revision_tools.py', d: 1, t: 'Create a revision, assign to sheets.' },

    /* ---- Interop ---- */
    { g: 'Interop', n: 'export_ifc', s: 'WRITE', m: 'interop_tools.py', d: 1, t: 'Export to IFC2x3 or IFC4.' },
    { g: 'Interop', n: 'link_file', s: 'WRITE', m: 'interop_tools.py', d: 1, t: 'Link DWG, DXF, DGN, SAT, SKP, 3DM, RVT.' },
    { g: 'Interop', n: 'load_family', s: 'WRITE', m: 'family_tools.py', d: 1, t: 'Load a .rfa from disk.' },
    { g: 'Interop', n: 'save_document', s: 'WRITE', m: 'document_tools.py', d: 1, t: 'Save or Save-As the model.' },

    /* ---- Advanced ---- */
    { g: 'Advanced', n: 'execute_revit_code', s: 'WRITE', m: 'code_execution_tools.py', d: 1, t: 'Run IronPython inside the Revit session.' }
  ];

  var GROUP_ORDER = ['Create', 'Query', 'Modify', 'Analyze', 'Document', 'Interop', 'Advanced'];

  window.REVIT_TOOLS = TOOLS;
  window.REVIT_GROUPS = GROUP_ORDER;
  window.REVIT_DOC_COUNT = TOOLS.filter(function (t) { return t.d === 1; }).length;
})();
