#!/usr/bin/env python3
"""
check_agents.py — Integridad estructural del harness (raíz y vaults).

Comprueba:
  - Raíz: inventario mínimo v2 (AGENTS.md, CLAUDE.md, index.md, CONTEXTO_ACTIVO.md,
    memory.md, TODO.md, CAPTURA.md, README.md, ROADMAP.md, config.json),
    CLAUDE.md real (no symlink), AGENTS.md < 24 KB y config.json válido.
  - Cada vault (carpeta con AGENTS.md): AGENTS.md, index.md, log.md y TODO.md presentes;
    AGENTS.md con fecha updated:.

Uso:
    python .opencode/scripts/check_agents.py
    python .opencode/scripts/check_agents.py --vault ejemplo
Solo stdlib. Exit 1 si hay problemas estructurales.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import RAIZ, SKIP_DIRS, vaults_de_la_raiz  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ_REQUERIDA = [
    "AGENTS.md",
    "CLAUDE.md",
    "index.md",
    "CONTEXTO_ACTIVO.md",
    "memory.md",
    "TODO.md",
    "CAPTURA.md",
    "README.md",
    "ROADMAP.md",
    "CHANGELOG.md",
    "config.json",
    "agentes.json",
]
VAULT_REQUERIDOS = ["AGENTS.md", "index.md", "log.md", "TODO.md"]
MAX_AGENTS_BYTES = 24 * 1024


def ultima_edicion(vault: Path) -> tuple[datetime, str]:
    """(fecha, fichero) del .md modificado más reciente dentro del vault."""
    latest, latest_f = datetime.min, ""
    for raiz_dir, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if not f.endswith(".md"):
                continue
            fp = Path(raiz_dir) / f
            mtime = datetime.fromtimestamp(fp.stat().st_mtime)
            if mtime > latest:
                latest, latest_f = mtime, fp.relative_to(vault).as_posix()
    return latest, latest_f


def check_raiz(raiz: Path = RAIZ) -> tuple[list[str], list[str]]:
    problemas: list[str] = []
    notas: list[str] = []

    for nombre in RAIZ_REQUERIDA:
        if not (raiz / nombre).is_file():
            problemas.append(f"raíz: falta {nombre}")

    claude_md = raiz / "CLAUDE.md"
    if claude_md.exists() and claude_md.is_symlink():
        problemas.append("raíz: CLAUDE.md no debe ser symlink (copia mínima para Windows)")

    agents_md = raiz / "AGENTS.md"
    if agents_md.is_file():
        sz = agents_md.stat().st_size
        if sz >= MAX_AGENTS_BYTES:
            problemas.append(f"raíz: AGENTS.md supera tope de 24 KB ({sz} bytes)")
        elif sz > 16 * 1024:
            notas.append(f"AGENTS.md por encima del objetivo 10-14 KB ({sz / 1024:.1f} KB)")

    cfg_path = raiz / "config.json"
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            if "schema_base" not in cfg or "comun" not in cfg:
                problemas.append("raíz: config.json no tiene estructura v3.0 (schema_base/comun)")
        except json.JSONDecodeError as exc:
            problemas.append(f"raíz: config.json no es JSON válido: {exc}")

    return problemas, notas


def check_vault(vault: Path) -> tuple[list[str], list[str]]:
    """Devuelve (problemas_estructurales, notas_informativas)."""
    problemas: list[str] = []
    notas: list[str] = []

    for nombre in VAULT_REQUERIDOS:
        if not (vault / nombre).is_file():
            problemas.append(f"falta {nombre}")

    agents = vault / "AGENTS.md"
    if agents.is_file():
        texto = agents.read_text(encoding="utf-8", errors="replace")
        m = re.search(r"updated:\s*(\d{4}-\d{2}-\d{2})", texto[:500])
        if not m:
            problemas.append("AGENTS.md sin fecha updated:")
        else:
            fecha = datetime.strptime(m.group(1), "%Y-%m-%d")
            ultima, fichero = ultima_edicion(vault)
            if ultima > datetime.min:
                dias = (ultima.date() - fecha.date()).days
                if dias > 0:
                    notas.append(
                        f"AGENTS.md sin tocar {dias} días (última edición del vault: {fichero})"
                    )
    return problemas, notas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Integridad estructural del harness y vaults.")
    ap.add_argument("--vault", default="", help="un vault concreto (carpeta con AGENTS.md)")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (útil para tests)")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    problemas_raiz, notas_raiz = check_raiz(raiz)

    if args.vault:
        vaults = [raiz / args.vault]
        if not vaults[0].is_dir():
            print(f"NO EXISTE el vault: {vaults[0]}")
            return 1
    else:
        vaults = vaults_de_la_raiz(raiz)

    informes = {v.name: check_vault(v) for v in vaults}

    print(f"HARNESS: {raiz.name}")
    if problemas_raiz:
        print("Raíz: ⚠️  " + " · ".join(problemas_raiz))
    else:
        print("Raíz: ✅")
    for n in notas_raiz:
        print(f"  ℹ️  raíz: {n}")

    for nombre, (probs, notas) in informes.items():
        if probs:
            print(f"{nombre}: ⚠️  " + " · ".join(probs))
        else:
            print(f"{nombre}: ✅ contrato, índice, registro y TODO al día")
        for n in notas:
            print(f"  ℹ️  {nombre}: {n}")

    total = len(problemas_raiz) + sum(len(p) for p, _ in informes.values())
    if total:
        print(f"\nCOMPATIBILIDAD: {total} problema(s)")
        return 1
    print("\nCOMPATIBILIDAD: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
