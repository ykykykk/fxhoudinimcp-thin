"""Direct HTTP RPC CLI for Houdini's hwebserver bridge (fxhoudinimcp 2.31.0).

Allows calling any Houdini bridge command, running local Python script files,
or discovering running Houdini instances without going through all 216 MCP tools.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import os
from pathlib import Path

from fxhoudinimcp.bridge import NO_TIMEOUT, HoudiniBridge, find_servers


async def _resolve_bridge(host: str, port: int | None) -> HoudiniBridge:
    if port is not None:
        return HoudiniBridge(host=host, port=port, timeout=NO_TIMEOUT)
    pinned = os.getenv("HOUDINI_PORT")
    if pinned:
        return HoudiniBridge(host=host, port=int(pinned), timeout=NO_TIMEOUT)
    servers = await find_servers(host, 8100)
    if not servers:
        raise RuntimeError(f"No live FXHoudini plugin found on {host}:8100..8115")
    if len(servers) > 1:
        ports = [s["port"] for s in servers]
        raise RuntimeError(f"Multiple Houdini instances found on ports {ports}; pass --port explicitly")
    return HoudiniBridge(host=host, port=int(servers[0]["port"]), timeout=NO_TIMEOUT)


async def _run(args: argparse.Namespace) -> int:
    if args.health:
        servers = await find_servers(args.host, args.port or 8100)
        print(json.dumps({"servers": servers}, ensure_ascii=False, indent=2))
        return 0 if servers else 1

    bridge = await _resolve_bridge(args.host, args.port)
    try:
        if args.exec_file:
            code = Path(args.exec_file).read_text(encoding="utf-8")
            result = await bridge.execute("code.execute_python", {"code": code}, timeout=NO_TIMEOUT)
        elif args.command:
            params = json.loads(args.params) if args.params else {}
            if not isinstance(params, dict):
                raise ValueError("--params must decode to a JSON object")
            result = await bridge.execute(args.command, params, timeout=NO_TIMEOUT)
        else:
            raise SystemExit("Pass --health, --command, or --exec-file")

        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    finally:
        await bridge.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="FXHoudini direct HTTP RPC CLI")
    parser.add_argument("--host", default=os.getenv("HOUDINI_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=None, help="Explicit Houdini hwebserver port (default: auto-discover 8100..8115)")
    parser.add_argument("--health", action="store_true", help="Probe live Houdini plugin servers")
    parser.add_argument("--command", help="Bridge command name (e.g. scene.get_scene_summary)")
    parser.add_argument("--params", default="{}", help="JSON object of command parameters")
    parser.add_argument("--exec-file", help="Path to a Python script to run inside Houdini via code.execute_python")
    args = parser.parse_args()
    raise SystemExit(asyncio.run(_run(args)))


if __name__ == "__main__":
    main()
