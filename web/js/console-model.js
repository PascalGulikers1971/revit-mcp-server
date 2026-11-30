/* Pure query helpers for the tool blotter. No DOM. */
(function () {
  'use strict';

  function matchesQuery(tool, query) {
    if (!query) return true;
    var needle = query.toLowerCase();
    return (
      tool.n.indexOf(needle) !== -1 ||
      tool.g.toLowerCase().indexOf(needle) !== -1 ||
      tool.m.indexOf(needle) !== -1 ||
      tool.t.toLowerCase().indexOf(needle) !== -1
    );
  }

  function filterTools(tools, group, query) {
    return tools.filter(function (tool) {
      var inGroup = group === 'All' || tool.g === group;
      return inGroup && matchesQuery(tool, query);
    });
  }

  function sortTools(tools, key, direction) {
    var factor = direction === 'desc' ? -1 : 1;
    return tools.slice().sort(function (a, b) {
      var left = String(a[key]).toLowerCase();
      var right = String(b[key]).toLowerCase();
      if (left === right) return factor * a.n.localeCompare(b.n);
      return left < right ? -factor : factor;
    });
  }

  function groupCounts(tools) {
    var counts = { All: tools.length };
    tools.forEach(function (tool) {
      counts[tool.g] = (counts[tool.g] || 0) + 1;
    });
    return counts;
  }

  function mcpCall(tool) {
    return '{\n  "method": "tools/call",\n  "params": {\n    "name": "' + tool.n + '",\n    "arguments": {}\n  }\n}';
  }

  window.ConsoleModel = {
    filterTools: filterTools,
    sortTools: sortTools,
    groupCounts: groupCounts,
    mcpCall: mcpCall
  };
})();
