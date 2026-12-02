# fxhoudinimcp-thin

Thin MCP profile wrapper and direct HTTP RPC CLI built around [healkeiser/fxhoudinimcp](https://github.com/healkeiser/fxhoudinimcp) (v2.31.0).

## Contents

- `thin_server.py`: Wraps `fxhoudinimcp.server.mcp`, keeping 12 curated high-leverage tools (`get_houdini_connection_status`, `get_scene_summary`, `get_network_overview`, `get_node_errors_detailed`, `find_error_nodes`, `execute_python`, `execute_hscript`, `get_geometry_info`, `get_attrib_stats`, `capture_screenshot`, `render_viewport`, `save_scene`) while retaining all resources, progress heartbeats, and port auto-discovery.
  - Set `FXHOUDINIMCP_TOOL_PROFILE=full` to restore all upstream tools.
  - Set `FXHOUDINIMCP_EXTRA_TOOLS=tool1,tool2` to keep additional tools under `thin`.
- `houdini_rpc_cli.py`: Direct HTTP RPC CLI talking to Houdini's `hwebserver` (`127.0.0.1:8100..8115`) via `fxhoudinimcp.bridge`:
  - `--health`: probe running Houdini instances
  - `--command <cmd> --params '<json>'`: call any upstream bridge command directly
  - `--exec-file <script.py>`: execute a Python file via `code.execute_python`
