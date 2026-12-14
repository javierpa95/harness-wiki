#!/usr/bin/env python3
"""
check_schema.py — Validador determinista de frontmatter v3.0 usando _esquema.py.

Uso:
    python .opencode/scripts/check_schema.py --all
    python .opencode/scripts/check_schema.py --vault ejemplo
    python .opencode/scripts/check_schema.py --all --ratchet
    python .opencode/scripts/check_schema.py --all --out informe.json
Solo stdlib. Exit 1 si hay errores (o si empeora respecto al baseline --ratchet).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import (  # noqa: E402
    RAIZ,
    SKIP_DIRS,
    cargar_config,
    es_exenta,
    validar_texto,
    vaults_de_la_raiz,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MAX_ITEMS = 50
DEFAULT_RATCHET = RAIZ / ".opencode" / "state" / "schema_ratchet.json"


def escanear_vault(vault: Path, cfg: dict[str, Any]) -> dict[str, Any]:
    """Escanea todas las notas no exentas de un vault contra config.json v3.0."""
    problemas_por_codigo: dict[str, list[dict[str, str]]] = {}
    avisos_por_codigo: dict[str, list[dict[str, str]]] = {}
    censo_tipos: Counter[str] = Counter()
    censo_estados: Counter[str] = Counter()
    censo_madurez: Counter[str] = Counter()
    total_escaneadas = 0
    total_errores = 0
    total_avisos = 0

    for raiz_dir, dirs, files in os.walk(vault):
        dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS and not d.startswith(".")]
        for f in sorted(files):
            if not f.endswith(".md"):
                continue
            fp = Path(raiz_dir) / f
            if es_exenta(fp, vault):
                continue
            rel = fp.relative_to(vault).as_posix()
            total_escaneadas += 1
            try:
                texto = fp.read_text(encoding="utf-8", errors="replace")
            except OSError as exc:
                problemas_por_codigo.setdefault("yaml_roto", []).append(
                    {"f": rel, "d": f"lectura: {exc}"}
                )
                total_errores += 1
                continue

            res = validar_texto(texto, cfg, vault_name=vault.name, es_nueva=False)
            datos = res["datos"] or {}
            if datos.get("tipo") and not any(e["codigo"] == "tipo_invalido" for e in res["errores"]):
                censo_tipos[str(datos["tipo"])] += 1
            if datos.get("estado"):
                censo_estados[str(datos["estado"])] += 1
            if datos.get("madurez"):
                censo_madurez[str(datos["madurez"])] += 1

            for err in res["errores"]:
                problemas_por_codigo.setdefault(err["codigo"], []).append(
                    {"f": rel, "d": err["detalle"]}
                )
                total_errores += 1
            for av in res["avisos"]:
                avisos_por_codigo.setdefault(av["codigo"], []).append(
                    {"f": rel, "d": av["detalle"]}
                )
                total_avisos += 1

    def cap(lista: list[dict[str, str]]) -> list[Any]:
        if len(lista) <= MAX_ITEMS:
            return lista
        return lista[:MAX_ITEMS] + [f"…y {len(lista) - MAX_ITEMS} más"]

    return {
        "meta": {
            "vault": vault.name,
            "generado": str(date.today()),
            "notas_escaneadas": total_escaneadas,
            "errores": total_errores,
            "avisos": total_avisos,
        },
        "resumen": {k: len(v) for k, v in problemas_por_codigo.items()},
        "resumen_avisos": {k: len(v) for k, v in avisos_por_codigo.items()},
        "censo": {
            k: dict(c.most_common())
            for k, c in (
                ("tipo", censo_tipos),
                ("estado", censo_estados),
                ("madurez", censo_madurez),
            )
            if c
        },
        "problemas": {k: cap(v) for k, v in problemas_por_codigo.items()},
        "avisos": {k: cap(v) for k, v in avisos_por_codigo.items()},
    }


def evaluar_ratchet(informes: list[dict[str, Any]], ratchet_path: Path) -> tuple[bool, str]:
    """
    Modo trinquete: evita regresiones.
    - Si existe baseline y sube el total de errores en algún vault -> fallo.
    - Si mantiene o mejora -> actualiza el baseline y pasa.
    """
    actual = {inf["meta"]["vault"]: inf["meta"]["errores"] for inf in informes}
    if ratchet_path.is_file():
        previo = json.loads(ratchet_path.read_text(encoding="utf-8")).get("errores_por_vault", {})
        regresiones = []
        for v, err_now in actual.items():
            err_prev = previo.get(v, 0)
            if err_now > err_prev:
                regresiones.append(f"{v}: {err_prev} -> {err_now}")
        if regresiones:
            return False, "RATCHET FALLO (empeoró el esquema): " + ", ".join(regresiones)

    ratchet_path.parent.mkdir(parents=True, exist_ok=True)
    ratchet_path.write_text(
        json.dumps(
            {"updated": str(date.today()), "errores_por_vault": actual},
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return True, f"RATCHET OK ({ratchet_path.relative_to(RAIZ).as_posix() if ratchet_path.is_relative_to(RAIZ) else ratchet_path})"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Validador determinista de esquema YAML v3.0.")
    ap.add_argument("--all", action="store_true", help="escanear todos los vaults (por defecto)")
    ap.add_argument("--vault", default="", help="un vault concreto (carpeta con AGENTS.md)")
    ap.add_argument("--out", default="", help="guardar informe JSON en fichero")
    ap.add_argument(
        "--ratchet",
        nargs="?",
        const=str(DEFAULT_RATCHET),
        default="",
        help="activar modo trinquete contra baseline JSON (opcional: ruta del baseline)",
    )
    ap.add_argument("--strict", action="store_true", help="tratar avisos legacy como fallo")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (útil para tests)")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    cfg = cargar_config(raiz)

    if args.vault:
        vaults = [raiz / args.vault]
        if not vaults[0].is_dir():
            print(f"NO EXISTE el vault: {vaults[0]}")
            return 1
    else:
        vaults = vaults_de_la_raiz(raiz)

    informes = [escanear_vault(v, cfg) for v in vaults]
    total_errores = 0
    total_avisos = 0

    for inf in informes:
        meta = inf["meta"]
        total_errores += meta["errores"]
        total_avisos += meta["avisos"]
        print(
            f"ESQUEMA: {meta['vault']}  ·  {meta['notas_escaneadas']} notas  ·  "
            f"config v{cfg.get('version')}"
        )
        print(f"Problemas: {json.dumps(inf['resumen'], ensure_ascii=False)}")
        if inf["resumen_avisos"]:
            print(f"Avisos legacy: {json.dumps(inf['resumen_avisos'], ensure_ascii=False)}")
        for codigo, items in inf["problemas"].items():
            for item in items[:10]:
                if isinstance(item, dict):
                    print(f"  - [{codigo}] {item['f']}: {item['d']}")
                else:
                    print(f"  - [{codigo}] {item}")

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(informes, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        print(f"Informe JSON: {out_path}")

    if args.ratchet:
        ok, msg = evaluar_ratchet(informes, Path(args.ratchet))
        print(msg)
        return 0 if ok else 1

    if total_errores > 0 or (args.strict and total_avisos > 0):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
