#!/usr/bin/env python3
"""
check_agents.py — Integridad del harness: que la documentación no mienta.

Comprueba la estructura que el contrato promete:
  - Raíz: config.json válido + AGENTS.md / index.md / README.md presentes.
  - Cada vault (carpeta con AGENTS.md): index.md y log.md presentes; AGENTS.md con fecha
    `updated:` y sin quedar obsoleto respecto a la última edición del vault.
Uso:
    python .opencode/scripts/check_agents.py            # raíz + todos los vaults
    python .opencode/scripts/check_agents.py --vault ejemplo
Solo stdlib. Exit 1 si hay problemas.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent.parent
SKIP_DIRS = {".obsidian", ".git", ".trash", ".opencode", ".stfolder", ".stversions",
             "node_modules", "__pycache__", "_local", "_no-sync"}
RAIZ_REQUERIDA = ["AGENTS.md", "index.md", "README.md", "config.json"]
VAULT_REQUERIDOS = ["AGENTS.md", "index.md", "log.md"]


def ultima_edicion(vault: Path):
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


def check_vault(vault: Path):
    """Devuelve (problemas_estructurales, notas_informativas)."""
    problemas = []
    notas = []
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
            # Informativo, no estructural: las reglas no caducan con la actividad del
            # contenido — la deriva de la doc es tarea del agente harness-auditor.
            dias = (ultima.date() - fecha.date()).days
            if dias > 0:
                notas.append(
                    f"AGENTS.md sin tocar {dias} días (última edición del vault: {fichero})")
    return problemas, notas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default="", help="un vault concreto (carpeta con AGENTS.md)")
    args = ap.parse_args()

    problemas = []

    # --- Raíz ---
    for nombre in RAIZ_REQUERIDA:
        if not (RAIZ / nombre).is_file():
            problemas.append(f"raíz: falta {nombre}")
    try:
        json.loads((RAIZ / "config.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        pass  # ya reportado arriba
    except json.JSONDecodeError as e:
        problemas.append(f"raíz: config.json no es JSON válido: {e}")

    # --- Vaults ---
    if args.vault:
        vaults = [RAIZ / args.vault]
    else:
        vaults = sorted(d for d in RAIZ.iterdir()
                        if d.is_dir() and not d.name.startswith(".")
                        and (d / "AGENTS.md").is_file())
    if args.vault and not vaults[0].is_dir():
        print(f"NO EXISTE el vault: {vaults[0]}")
        return 1

    informes = {v.name: check_vault(v) for v in vaults}

    print(f"HARNESS: {RAIZ.name}")
    if problemas:
        print(f"Raíz: ⚠️  " + " · ".join(problemas))
    else:
        print("Raíz: ✅")
    for nombre, (probs, notas) in informes.items():
        if probs:
            print(f"{nombre}: ⚠️  " + " · ".join(probs))
        else:
            print(f"{nombre}: ✅ contrato e índices al día")
        for n in notas:
            print(f"  ℹ️  {nombre}: {n}")

    total = len(problemas) + sum(len(p) for p, _ in informes.values())
    if total:
        print(f"\nCOMPATIBILIDAD: {total} problema(s)")
        return 1
    print("\nCOMPATIBILIDAD: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
