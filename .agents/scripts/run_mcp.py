#!/usr/bin/env python3
"""
run_mcp.py — Lanzador portable (Windows/POSIX) para el servidor MCP local vaultgraph.py.

Se invoca desde .agents/plugins/obsidian-vault/mcp_config.json o cualquier cliente MCP.
Solo stdlib.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent.parent
MCP_SCRIPT = RAIZ / ".opencode" / "mcp" / "vaultgraph.py"


def main() -> int:
    if not MCP_SCRIPT.is_file():
        sys.stderr.write(f"ERROR: no se encontró {MCP_SCRIPT}\n")
        return 1
    os.chdir(str(RAIZ))
    sys.path.insert(0, str(MCP_SCRIPT.parent))
    import vaultgraph  # type: ignore[import-not-found]

    return vaultgraph.main(sys.argv[1:])


if __name__ == "__main__":
    sys.exit(main())
