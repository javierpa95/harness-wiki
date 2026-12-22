#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gate.py — gate determinista único de Harness-Wiki.

Ejecuta en una sola orden las comprobaciones objetivas, sin LLM:
  Modo completo (sin --vault):
    1. sistema   check_sistema.py (8 categorías)
    2. agentes   check_agents.py (integridad estructural raíz + vaults)
    3. sync      sync_agentes.py --check (sincronía de agentes.json)
    4. enlaces   find_broken.py (wikilinks, adjuntos, anclas)
    5. tests     suite unittest (.opencode/scripts/tests, salvo --rapido)

  Modo acotado (--vault <nombre>):
    1. esquema   check_schema.py --vault <nombre>
    2. agentes   check_agents.py --vault <nombre>
    3. sync      sync_agentes.py --check
    4. enlaces   find_broken.py --vault <nombre>
    5. tests     suite unittest (.opencode/scripts/tests, salvo --rapido)

Uso:
    python -B .opencode/scripts/gate.py             # gate completo
    python -B .opencode/scripts/gate.py --rapido    # omite unittest
    python -B .opencode/scripts/gate.py --vault ejemplo
    python -B .opencode/scripts/gate.py --json
Solo stdlib. Exit 0 si TODOS los controles pasan; 1 si falla alguno.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

RAIZ = Path(__file__).resolve().parents[2]
SCRIPTS = Path(__file__).resolve().parent
TESTS = SCRIPTS / "tests"


def _ultima_linea(texto: str) -> str:
    lineas = [l.strip() for l in (texto or "").splitlines() if l.strip()]
    return lineas[-1] if lineas else ""


def _ejecutar(cmd: list[str], timeout: int = 300, preferir_stderr: bool = False) -> tuple[bool, str]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(RAIZ),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            env=env,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return False, f"timeout ({timeout}s)"
    except OSError as exc:
        return False, str(exc)
    if preferir_stderr:
        detalle = _ultima_linea(proc.stderr) or _ultima_linea(proc.stdout) or f"exit {proc.returncode}"
    else:
        detalle = _ultima_linea(proc.stdout) or _ultima_linea(proc.stderr) or f"exit {proc.returncode}"
    return proc.returncode == 0, detalle


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gate determinista único de Harness-Wiki.")
    ap.add_argument("--rapido", action="store_true", help="omite la suite unittest")
    ap.add_argument("--vault", default="", help="acota esquema, agentes y enlaces a un vault")
    ap.add_argument("--json", action="store_true", help="salida JSON estructurada")
    args = ap.parse_args(argv)

    py = sys.executable
    checks: list[tuple[str, bool, str]] = []

    if args.vault:
        checks.append(("esquema", *_ejecutar([
            py, "-B", str(SCRIPTS / "check_schema.py"), "--vault", args.vault,
        ])))
        checks.append(("agentes", *_ejecutar([
            py, "-B", str(SCRIPTS / "check_agents.py"), "--vault", args.vault,
        ])))
        checks.append(("sync", *_ejecutar([
            py, "-B", str(SCRIPTS / "sync_agentes.py"), "--check",
        ])))
        checks.append(("enlaces", *_ejecutar([
            py, "-B", str(SCRIPTS / "find_broken.py"), "--vault", args.vault,
        ])))
    else:
        checks.append(("sistema", *_ejecutar([
            py, "-B", str(SCRIPTS / "check_sistema.py"),
        ])))
        checks.append(("agentes", *_ejecutar([
            py, "-B", str(SCRIPTS / "check_agents.py"),
        ])))
        checks.append(("sync", *_ejecutar([
            py, "-B", str(SCRIPTS / "sync_agentes.py"), "--check",
        ])))
        checks.append(("enlaces", *_ejecutar([
            py, "-B", str(SCRIPTS / "find_broken.py"),
        ])))

    if not args.rapido:
        checks.append(("tests", *_ejecutar([
            py, "-B", "-m", "unittest", "discover",
            "-s", str(TESTS), "-t", str(SCRIPTS), "-q",
        ], preferir_stderr=True)))

    pasados = sum(1 for _, ok, _ in checks if ok)
    total = len(checks)
    ok_global = pasados == total
    resumen = {
        "ok": ok_global,
        "pasados": pasados,
        "total": total,
        "checks": [{"id": cid, "ok": ok, "detalle": det} for cid, ok, det in checks],
    }
    if args.json:
        print(json.dumps(resumen, ensure_ascii=False, indent=2))
    else:
        for cid, ok, det in checks:
            print(f"[{'OK' if ok else 'FALLO'}] {cid}: {det}")
        print(f"GATE: {'OK' if ok_global else 'FALLO'} · {pasados}/{total}")
    return 0 if ok_global else 1


if __name__ == "__main__":
    sys.exit(main())
