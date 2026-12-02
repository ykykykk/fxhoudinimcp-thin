"""Thin profile wrapper around fxhoudinimcp (v2.31.0).

Exposes 12 curated high-leverage tools (inspection, execution, error diagnosis,
geometry/attribute stats, viewport capture/render, save) while retaining all
resources, progress heartbeats, and auto-port discovery. Set
FXHOUDINIMCP_TOOL_PROFILE=full to expose all upstream tools without filtering.
"""

from __future__ import annotations

import logging
import os

from fxhoudinimcp import prompts as _prompts  # noqa: F401
from fxhoudinimcp import resources as _resources  # noqa: F401
from fxhoudinimcp import tools as _tools  # noqa: F401
from fxhoudinimcp._sdk import run_server
from fxhoudinimcp.server import mcp

THIN_TOOLS: frozenset[str] = frozenset(
    {
        "get_houdini_connection_status",
        "get_scene_summary",
        "get_network_overview",
        "get_node_errors_detailed",
        "find_error_nodes",
        "execute_python",
        "execute_hscript",
        "get_geometry_info",
        "get_attrib_stats",
        "capture_screenshot",
        "render_viewport",
        "save_scene",
    }
)


def apply_tool_profile() -> str:
    profile = os.getenv("FXHOUDINIMCP_TOOL_PROFILE", "thin").strip().lower()
    if profile == "full":
        return "full"
    if profile != "thin":
        raise ValueError(
            f"Unsupported FXHOUDINIMCP_TOOL_PROFILE={profile!r}; expected 'thin' or 'full'."
        )

    extra = {
        item.strip()
        for item in os.getenv("FXHOUDINIMCP_EXTRA_TOOLS", "").split(",")
        if item.strip()
    }
    keep = THIN_TOOLS | extra

    registered = [tool.name for tool in mcp._tool_manager.list_tools()]
    for name in registered:
        if name not in keep:
            mcp.remove_tool(name)

    return "thin"


def main() -> None:
    log_level = os.getenv("LOG_LEVEL", "INFO").upper()
    logging.basicConfig(level=getattr(logging, log_level, logging.INFO))
    profile = apply_tool_profile()
    logging.getLogger(__name__).info(
        "Starting FXHoudini MCP (%s profile, %d tools)",
        profile,
        len(mcp._tool_manager.list_tools()),
    )
    transport = os.getenv("MCP_TRANSPORT", "stdio")
    run_server(mcp, transport=transport)


if __name__ == "__main__":
    main()
