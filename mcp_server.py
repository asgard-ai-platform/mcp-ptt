#!/usr/bin/env python3
"""MCP stdio entrypoint for mcp-ptt."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import tools to trigger @mcp.tool registration side effects.
import tools.ptt_tools  # noqa: F401

from app import mcp


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
