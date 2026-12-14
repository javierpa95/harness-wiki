#!/usr/bin/env python3
"""
cierre_sesion.py — Asistente genérico de cierre de sesión (Git opcional).

1. Ejecuta validadores rápidos (esquema, harness, enlaces, sync).
2. Si Git está disponible y la raíz es un repositorio, agrupa los cambios por carpeta/ámbito
   y propone commits atómicos siguiendo `tipo(ámbito): descripción`.
3. No ejecuta commits automáticamente salvo que el humano los apruebe.

Uso:
    python .opencode/scripts/cierre_sesion.py
    python .opencode/scripts/cierre_sesion.py --json
Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import RAIZ  # noqa: E402
import check_sistema  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _ambito_de_ruta(ruta: str) -> str:
    norm = ruta.replace("\\", "/").strip('"')
    partes = norm.split("/")
    if len(partes) == 1:
        return "raiz"
    top = partes[0]
    if top == ".opencode":
        if len(partes) >= 2 and partes[1] in ("scripts", "skills", "agents", "rules", "mcp"):
            return partes[1]
        return "harness"
    if top == ".agents":
        return "harness"
    return top


def _tipo_sugerido(estados: list[str], ambito: str) -> str:
    if all(e.startswith("?") or e.startswith("A") for e in estados):
        return "feat"
    if ambito in ("harness", "scripts", "raiz"):
        return "chore"
    return "docs"


def analizar_git(raiz: Path = RAIZ) -> dict[str, Any]:
    if not shutil.which("git"):
        return {"git_disponible": False, "en_repo": False, "grupos": []}
    check = subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=str(raiz),
        capture_output=True,
        text=True,
    )
    if check.returncode != 0:
        return {"git_disponible": True, "en_repo": False, "grupos": []}

    st = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=str(raiz),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    por_ambito: dict[str, list[dict[str, str]]] = defaultdict(list)
    for linea in st.stdout.splitlines():
        if len(linea) < 4:
            continue
        codigo = linea[:2]
        ruta = linea[3:].strip()
        if " -> " in ruta:
            ruta = ruta.split(" -> ", 1)[1].strip()
        ambito = _ambito_de_ruta(ruta)
        por_ambito[ambito].append({"estado": codigo.strip() or "M", "ruta": ruta})

    grupos = []
    for ambito, items in sorted(por_ambito.items()):
        tipo = _tipo_sugerido([i["estado"] for i in items], ambito)
        rutas = [i["ruta"] for i in items]
        grupos.append({
            "ambito": ambito,
            "tipo_sugerido": tipo,
            "mensaje_sugerido": f"{tipo}({ambito}): actualizar {len(rutas)} fichero(s)",
            "ficheros": rutas,
        })
    return {"git_disponible": True, "en_repo": True, "grupos": grupos}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Resumen de cierre de sesión (Git opcional).")
    ap.add_argument("--json", action="store_true", help="salida JSON")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    diag = check_sistema.ejecutar(raiz=raiz, only=["esquema", "harness", "enlaces", "sync"])
    git_info = analizar_git(raiz)
    hay_fail = any(v["estado"] == "FAIL" for v in diag.values())

    if args.json:
        print(json.dumps({"diagnostico": diag, "git": git_info}, ensure_ascii=False, indent=2))
        return 1 if hay_fail else 0

    print("CIERRE DE SESION — comprobaciones rápidas:")
    for cat, res in diag.items():
        print(f"  - {cat:10s} [{res['estado']}] {res['resumen']}")

    print("\nGIT:")
    if not git_info["git_disponible"]:
        print("  ℹ️  Git no instalado (opcional en Harness-Wiki).")
    elif not git_info["en_repo"]:
        print("  ℹ️  Esta carpeta no es un repositorio Git (opcional).")
    elif not git_info["grupos"]:
        print("  ✅ Árbol de trabajo limpio (sin cambios pendientes).")
    else:
        print("  Propuesta de commits atómicos por ámbito:")
        for g in git_info["grupos"]:
            print(f"    • {g['mensaje_sugerido']}")
            for f in g["ficheros"][:8]:
                print(f"        - {f}")
            if len(g["ficheros"]) > 8:
                print(f"        …y {len(g['ficheros']) - 8} más")

    return 1 if hay_fail else 0


if __name__ == "__main__":
    sys.exit(main())
