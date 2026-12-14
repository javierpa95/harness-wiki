#!/usr/bin/env python3
"""
nota.py — Gestión determinista de notas Markdown según config.json v3.0.

Subcomandos:
    crear       Crea una nota nueva con YAML v3.0 válido.
    validar     Valida una o varias notas con _esquema.py.
    normalizar  Aplica migraciones seguras (alias, tipos EN, madurez) a una nota.
    types-json  Emite en JSON los tipos, estados y valores cerrados de config.json.

Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import (  # noqa: E402
    RAIZ,
    cargar_config,
    normalizar_datos,
    parse_frontmatter,
    perfil_de_vault,
    render_frontmatter,
    validar_datos,
    validar_texto,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def _slugify(titulo: str) -> str:
    s = titulo.strip().lower()
    reemplazos = str.maketrans("áéíóúüñ", "aeiouun")
    s = s.translate(reemplazos)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "nota"


def _detectar_vault(path: Path, raiz: Path) -> str | None:
    try:
        rel = path.resolve().relative_to(raiz.resolve())
        if len(rel.parts) >= 2:
            return rel.parts[0]
    except ValueError:
        pass
    return None


def cmd_crear(args: argparse.Namespace, raiz: Path) -> int:
    cfg = cargar_config(raiz)
    vault_dir = raiz / args.vault
    if not vault_dir.is_dir():
        print(f"ERROR: el vault '{args.vault}' no existe en {raiz}")
        return 1

    hoy = str(date.today())
    datos: dict[str, Any] = {
        "title": args.titulo,
        "tipo": args.tipo,
        "created": hoy,
        "updated": hoy,
    }
    estado_tipos = set(cfg.get("schema_base", {}).get("estado_solo_para_tipos", []))
    if args.estado:
        datos["estado"] = args.estado
    elif args.tipo in estado_tipos:
        datos["estado"] = "pendiente"

    if args.madurez:
        datos["madurez"] = args.madurez
    elif args.tipo in ("zettel", "tema"):
        datos["madurez"] = "semilla"

    tags = [t.strip() for t in args.tags.split(",") if t.strip()] if args.tags else [args.vault]
    datos["tags"] = tags

    res = validar_datos(datos, cfg, vault_name=args.vault, es_nueva=True)
    if res["errores"]:
        print("ERROR: los metadatos no cumplen config.json v3.0:")
        for e in res["errores"]:
            print(f"  - [{e['codigo']}] {e['detalle']}")
        return 1

    rel_destino = Path(args.ruta) if args.ruta else Path(f"{_slugify(args.titulo)}.md")
    if rel_destino.suffix.lower() != ".md":
        rel_destino = rel_destino.with_suffix(".md")
    destino = vault_dir / rel_destino

    contenido = render_frontmatter(datos) + f"# {args.titulo}\n\n"
    if args.dry_run:
        print(f"[DRY-RUN] Crearía: {destino}")
        print(contenido)
        return 0

    if destino.exists() and not args.force:
        print(f"ERROR: el fichero ya existe: {destino} (usa --force para sobrescribir)")
        return 1

    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(contenido, encoding="utf-8")
    print(f"OK: nota creada en {destino.relative_to(raiz).as_posix()}")
    return 0


def cmd_validar(args: argparse.Namespace, raiz: Path) -> int:
    cfg = cargar_config(raiz)
    exit_code = 0
    for ruta_str in args.rutas:
        fp = Path(ruta_str)
        if not fp.is_absolute():
            fp = (raiz / fp).resolve()
        if not fp.is_file():
            print(f"ERROR: no existe {ruta_str}")
            exit_code = 1
            continue
        vault_name = args.vault or _detectar_vault(fp, raiz)
        texto = fp.read_text(encoding="utf-8", errors="replace")
        res = validar_texto(texto, cfg, vault_name=vault_name, es_nueva=args.nueva)
        if res["errores"]:
            exit_code = 1
            print(f"ERROR: {ruta_str}")
            for e in res["errores"]:
                print(f"  - [{e['codigo']}] {e['detalle']}")
        else:
            print(f"OK: {ruta_str}")
        for av in res["avisos"]:
            print(f"  AVISO [{av['codigo']}]: {av['detalle']}")
    return exit_code


def cmd_normalizar(args: argparse.Namespace, raiz: Path) -> int:
    cfg = cargar_config(raiz)
    exit_code = 0
    for ruta_str in args.rutas:
        fp = Path(ruta_str)
        if not fp.is_absolute():
            fp = (raiz / fp).resolve()
        if not fp.is_file():
            print(f"ERROR: no existe {ruta_str}")
            exit_code = 1
            continue
        texto = fp.read_text(encoding="utf-8", errors="replace")
        datos, cuerpo, err = parse_frontmatter(texto)
        if datos is None:
            print(f"ERROR: {ruta_str} ({err})")
            exit_code = 1
            continue
        nuevo, cambios = normalizar_datos(datos, cfg)
        if not cambios:
            print(f"SIN CAMBIOS: {ruta_str}")
            continue
        print(f"CAMBIOS ({ruta_str}):")
        for c in cambios:
            print(f"  - {c}")
        if args.write:
            fp.write_text(render_frontmatter(nuevo) + cuerpo, encoding="utf-8")
            vault_name = args.vault or _detectar_vault(fp, raiz)
            res = validar_datos(nuevo, cfg, vault_name=vault_name, es_nueva=False)
            if res["errores"]:
                print("  ⚠️  Quedan errores tras normalizar:")
                for e in res["errores"]:
                    print(f"    - [{e['codigo']}] {e['detalle']}")
                exit_code = 1
            else:
                print(f"  ✅ Escrito y validado: {ruta_str}")
        else:
            print("  (modo simulación; pasa --write para aplicar)")
    return exit_code


def cmd_types_json(args: argparse.Namespace, raiz: Path) -> int:
    cfg = cargar_config(raiz)
    perfil = perfil_de_vault(cfg, args.vault or None)
    salida = {
        "version": cfg.get("version"),
        "vault": args.vault or None,
        "perfil": perfil["nombre"],
        "requeridos_nueva_nota": cfg.get("schema_base", {}).get("requeridos_nueva_nota", []),
        "estado_solo_para_tipos": cfg.get("schema_base", {}).get("estado_solo_para_tipos", []),
        "tipos": perfil["tipos"],
        "estados": perfil["estados"],
        "valores_cerrados": perfil["valores_cerrados"],
        "campos_por_tipo": perfil["campos_por_tipo"],
    }
    print(json.dumps(salida, ensure_ascii=False, indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="CLI determinista de notas YAML v3.0.")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (útil para tests)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_crear = sub.add_parser("crear", help="crear nota con YAML v3.0 válido")
    p_crear.add_argument("--vault", required=True, help="nombre del vault destino")
    p_crear.add_argument("--titulo", required=True, help="título de la nota")
    p_crear.add_argument("--tipo", default="zettel", help="tipo de nota (config.json)")
    p_crear.add_argument("--ruta", default="", help="ruta relativa dentro del vault")
    p_crear.add_argument("--madurez", default="", help="valor de madurez (semilla/brote/perenne)")
    p_crear.add_argument("--estado", default="", help="estado (solo tarea/proyecto/protocolo)")
    p_crear.add_argument("--tags", default="", help="tags separados por coma")
    p_crear.add_argument("--dry-run", action="store_true", help="mostrar sin escribir")
    p_crear.add_argument("--force", action="store_true", help="sobrescribir si ya existe")

    p_val = sub.add_parser("validar", help="validar una o varias notas")
    p_val.add_argument("rutas", nargs="+", help="ficheros .md a validar")
    p_val.add_argument("--vault", default="", help="forzar perfil de vault")
    p_val.add_argument("--nueva", action="store_true", help="exigir created (rechazar legacy)")

    p_norm = sub.add_parser("normalizar", help="normalizar frontmatter según migraciones")
    p_norm.add_argument("rutas", nargs="+", help="ficheros .md a normalizar")
    p_norm.add_argument("--vault", default="", help="forzar perfil de vault")
    p_norm.add_argument("--write", action="store_true", help="aplicar cambios en disco")

    p_types = sub.add_parser("types-json", help="mostrar tipos y valores cerrados en JSON")
    p_types.add_argument("--vault", default="", help="perfil de un vault concreto")

    args = ap.parse_args(argv)
    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ

    if args.cmd == "crear":
        return cmd_crear(args, raiz)
    if args.cmd == "validar":
        return cmd_validar(args, raiz)
    if args.cmd == "normalizar":
        return cmd_normalizar(args, raiz)
    if args.cmd == "types-json":
        return cmd_types_json(args, raiz)
    return 1


if __name__ == "__main__":
    sys.exit(main())
