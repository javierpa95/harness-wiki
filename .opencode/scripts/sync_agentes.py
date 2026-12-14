#!/usr/bin/env python3
"""
sync_agentes.py — Propaga modelos desde agentes.json (raíz) a .opencode/agents/*.md.

Si un rol tiene `"model": null`, se omite el campo `model:` del agente (hereda el modelo
por defecto del harness). Si tiene un string `"proveedor/modelo"`, se inserta o actualiza.

Uso:
    python .opencode/scripts/sync_agentes.py --show      # muestra roles y agentes asignados
    python .opencode/scripts/sync_agentes.py --dry-run   # simula cambios sin escribir
    python .opencode/scripts/sync_agentes.py             # aplica sincronización
    python .opencode/scripts/sync_agentes.py --check     # verifica sincronía (exit 1 si deriva)

Solo stdlib.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import RAIZ  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_FRONTMATTER = re.compile(r"\A(---\r?\n)(.*?)(\r?\n---\r?\n?)", re.S)
RE_MODEL_LINE = re.compile(r"^model:\s*(.*)$", re.M)


def cargar_agentes_json(raiz: Path = RAIZ) -> dict[str, Any]:
    path = raiz / "agentes.json"
    if not path.is_file():
        raise FileNotFoundError(f"No existe {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def resolver_rol(nombre_agente: str, mapeo: dict[str, str]) -> str | None:
    if nombre_agente in mapeo:
        return mapeo[nombre_agente]
    for patron, rol in mapeo.items():
        if "*" in patron and fnmatch.fnmatch(nombre_agente, patron):
            return rol
    return None


def extraer_model_actual(texto: str) -> str | None:
    m = RE_FRONTMATTER.match(texto)
    if not m:
        return None
    fm = m.group(2)
    mm = RE_MODEL_LINE.search(fm)
    if not mm:
        return None
    val = mm.group(1).strip().strip('"').strip("'")
    return val or None


def aplicar_model_a_texto(texto: str, modelo_deseado: str | None) -> str:
    m = RE_FRONTMATTER.match(texto)
    if not m:
        raise ValueError("El fichero de agente no tiene frontmatter YAML válido")
    apertura, fm, cierre = m.group(1), m.group(2), m.group(3)
    resto = texto[m.end() :]
    nl = "\r\n" if "\r\n" in apertura else "\n"

    lineas = fm.splitlines()
    sin_model = [l for l in lineas if not re.match(r"^model:\s*", l)]

    if modelo_deseado:
        nueva_linea = f"model: {modelo_deseado}"
        # Insertar tras mode: si existe, o al inicio
        idx_mode = next((i for i, l in enumerate(sin_model) if l.startswith("mode:")), -1)
        if idx_mode >= 0:
            sin_model.insert(idx_mode + 1, nueva_linea)
        else:
            sin_model.insert(0, nueva_linea)

    nuevo_fm = nl.join(sin_model)
    return apertura + nuevo_fm + cierre + resto


def planificar_sync(raiz: Path = RAIZ) -> list[dict[str, Any]]:
    cfg = cargar_agentes_json(raiz)
    roles = cfg.get("roles", {})
    mapeo = cfg.get("mapeo_agentes", {})
    agents_dir = raiz / ".opencode" / "agents"
    plan: list[dict[str, Any]] = []

    if not agents_dir.is_dir():
        return plan

    for fp in sorted(agents_dir.glob("*.md")):
        nombre = fp.stem
        rol = resolver_rol(nombre, mapeo)
        deseado = roles.get(rol, {}).get("model") if rol else None
        texto = fp.read_text(encoding="utf-8")
        actual = extraer_model_actual(texto)
        plan.append({
            "agente": nombre,
            "fichero": fp,
            "rol": rol or "(sin rol)",
            "actual": actual,
            "deseado": deseado,
            "cambia": actual != deseado,
        })
    return plan


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sincroniza agentes.json hacia .opencode/agents/*.md.")
    ap.add_argument("--show", action="store_true", help="mostrar roles y estado actual")
    ap.add_argument("--dry-run", action="store_true", help="simular sin modificar ficheros")
    ap.add_argument("--check", action="store_true", help="comprobar sincronía (exit 1 si deriva)")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (tests)")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    try:
        cfg = cargar_agentes_json(raiz)
        plan = planificar_sync(raiz)
    except (FileNotFoundError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

    if args.show:
        print("ROLES en agentes.json:")
        for rol, info in cfg.get("roles", {}).items():
            m = info.get("model")
            print(f"  - {rol:12s}: {m if m else 'null (hereda por defecto)'}")
        print("\nAGENTES (.opencode/agents/):")
        for item in plan:
            est = "SYNC" if not item["cambia"] else "DERIVA"
            print(
                f"  - {item['agente']:18s} rol={item['rol']:12s} "
                f"actual={item['actual'] or 'null'} deseado={item['deseado'] or 'null'} [{est}]"
            )
        return 0

    cambios = [p for p in plan if p["cambia"]]

    if args.check:
        if cambios:
            print(f"DERIVA: {len(cambios)} agente(s) desincronizado(s) con agentes.json:")
            for c in cambios:
                print(
                    f"  - {c['agente']}: actual={c['actual'] or 'null'} "
                    f"!= esperado={c['deseado'] or 'null'} (rol {c['rol']})"
                )
            return 1
        nulos = sum(1 for info in cfg.get("roles", {}).values() if info.get("model") is None)
        print(
            f"SYNC OK: {len(plan)} agente(s) sincronizado(s) con agentes.json "
            f"({nulos}/{len(cfg.get('roles', {}))} roles en null por defecto)."
        )
        return 0

    if not cambios:
        print(f"SIN CAMBIOS: los {len(plan)} agentes ya coinciden con agentes.json.")
        return 0

    for c in cambios:
        fp: Path = c["fichero"]
        if args.dry_run:
            print(
                f"[DRY-RUN] {c['agente']}: model {c['actual'] or 'null'} -> "
                f"{c['deseado'] or 'null'} (rol {c['rol']})"
            )
        else:
            nuevo = aplicar_model_a_texto(fp.read_text(encoding="utf-8"), c["deseado"])
            fp.write_text(nuevo, encoding="utf-8")
            print(
                f"OK: {c['agente']} actualizado ({c['actual'] or 'null'} -> {c['deseado'] or 'null'})"
            )
    if not args.dry_run:
        print("Recuerda reiniciar OpenCode tras cambiar agentes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
