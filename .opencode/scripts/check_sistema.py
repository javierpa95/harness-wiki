#!/usr/bin/env python3
"""
check_sistema.py — Diagnóstico modular integral del harness en 8 categorías universales.

Categorías:
    esquema     Validación de frontmatter YAML v3.0 contra config.json
    sync        Sincronía de agentes.json con los agentes (.opencode/agents/)
    legacy      Detección de fechas legacy, claves prohibidas o estado en notas de conocimiento
    plantillas  Comprobación de plantillas (tipo: plantilla o carpeta plantillas/)
    entorno     Python >= 3.10, ausencia de .venv dentro de vaults, disponibilidad opcional de git
    higiene     Conflictos de sync, secretos accidentales, tamaño AGENTS.md, TODO >120d, foco >3
    harness     Inventario mínimo raíz + vaults, CLAUDE.md real, bloques de memory.md
    enlaces     Wikilinks, adjuntos, anclas # y enlaces Markdown locales rotos

Uso:
    python .opencode/scripts/check_sistema.py
    python .opencode/scripts/check_sistema.py --only esquema,harness,enlaces
    python .opencode/scripts/check_sistema.py --skip sync
    python .opencode/scripts/check_sistema.py --json
Solo stdlib. Exit 1 si alguna categoría está en estado FAIL.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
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
    parse_frontmatter,
    validar_texto,
    vaults_de_la_raiz,
)
import check_agents  # noqa: E402
import check_schema  # noqa: E402
import find_broken  # noqa: E402
import memoria  # noqa: E402
import todo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CATEGORIAS = (
    "esquema",
    "sync",
    "legacy",
    "plantillas",
    "entorno",
    "higiene",
    "harness",
    "enlaces",
)


def _cat_esquema(raiz: Path) -> dict[str, Any]:
    cfg = cargar_config(raiz)
    vaults = vaults_de_la_raiz(raiz)
    errores = 0
    detalles: list[str] = []
    for v in vaults:
        inf = check_schema.escanear_vault(v, cfg)
        n_err = inf["meta"]["errores"]
        errores += n_err
        if n_err:
            detalles.append(f"{v.name}: {n_err} error(es) {inf['resumen']}")
    return {
        "estado": "FAIL" if errores else "OK",
        "resumen": f"{len(vaults)} vault(s), {errores} error(es)",
        "detalles": detalles,
    }


def _cat_sync(raiz: Path) -> dict[str, Any]:
    agentes_json = raiz / "agentes.json"
    sync_script = raiz / ".opencode" / "scripts" / "sync_agentes.py"
    if not agentes_json.is_file() or not sync_script.is_file():
        return {
            "estado": "INFO",
            "resumen": "agentes.json o sync_agentes.py aún no instalados",
            "detalles": [],
        }
    proc = subprocess.run(
        [sys.executable, str(sync_script), "--check", "--raiz", str(raiz)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out_lines = [l.strip() for l in (proc.stdout + "\n" + proc.stderr).splitlines() if l.strip()]
    return {
        "estado": "OK" if proc.returncode == 0 else "FAIL",
        "resumen": out_lines[0] if out_lines else f"exit {proc.returncode}",
        "detalles": out_lines[1:] if proc.returncode != 0 else [],
    }


def _cat_legacy(raiz: Path) -> dict[str, Any]:
    cfg = cargar_config(raiz)
    vaults = vaults_de_la_raiz(raiz)
    avisos: list[str] = []
    for v in vaults:
        inf = check_schema.escanear_vault(v, cfg)
        for codigo, items in inf["avisos"].items():
            for it in items:
                if isinstance(it, dict):
                    avisos.append(f"{v.name}/{it['f']}: [{codigo}] {it['d']}")
    return {
        "estado": "WARN" if avisos else "OK",
        "resumen": f"{len(avisos)} aviso(s) legacy",
        "detalles": avisos[:20],
    }


def _cat_plantillas(raiz: Path) -> dict[str, Any]:
    cfg = cargar_config(raiz)
    vaults = vaults_de_la_raiz(raiz)
    encontradas = 0
    errores: list[str] = []
    for v in vaults:
        for raiz_dir, dirs, files in os.walk(v):
            dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS and not d.startswith(".")]
            for f in sorted(files):
                if not f.endswith(".md"):
                    continue
                fp = Path(raiz_dir) / f
                if es_exenta(fp, v):
                    continue
                en_carpeta = any(
                    p.lower() in ("plantillas", "_plantillas", "templates")
                    for p in fp.relative_to(v).parts[:-1]
                )
                texto = fp.read_text(encoding="utf-8", errors="replace")
                datos, _, err = parse_frontmatter(texto)
                es_plantilla = en_carpeta or (isinstance(datos, dict) and datos.get("tipo") == "plantilla")
                if not es_plantilla:
                    continue
                encontradas += 1
                if err:
                    errores.append(f"{v.name}/{fp.relative_to(v).as_posix()}: {err}")
                    continue
                res = validar_texto(texto, cfg, vault_name=v.name, es_nueva=False)
                for e in res["errores"]:
                    errores.append(f"{v.name}/{fp.relative_to(v).as_posix()}: {e['detalle']}")
    return {
        "estado": "FAIL" if errores else "OK",
        "resumen": f"{encontradas} plantilla(s) revisada(s), {len(errores)} error(es)",
        "detalles": errores,
    }


def _cat_entorno(raiz: Path) -> dict[str, Any]:
    problemas: list[str] = []
    notas: list[str] = []
    py_ver = sys.version_info[:3]
    if py_ver < (3, 10):
        problemas.append(f"Python {py_ver[0]}.{py_ver[1]} < 3.10 recomendado")

    for v in vaults_de_la_raiz(raiz):
        for env_name in (".venv", "venv"):
            if (v / env_name).exists():
                problemas.append(f"entorno virtual prohibido dentro de vault: {v.name}/{env_name}")

    git_bin = shutil.which("git")
    notas.append(f"Python {py_ver[0]}.{py_ver[1]}.{py_ver[2]} · git={'sí' if git_bin else 'no (opcional)'}")
    return {
        "estado": "FAIL" if problemas else "OK",
        "resumen": "; ".join(notas),
        "detalles": problemas,
    }


def _cat_higiene(raiz: Path) -> dict[str, Any]:
    problemas: list[str] = []
    avisos: list[str] = []

    # 1. Conflictos de sync y posibles secretos (incluye .obsidian/, .opencode/ y .agents/:
    #    ocultar los directorios ocultos escondía conflictos reales de Syncthing)
    excluir_dirs = {".git", "node_modules", "__pycache__", ".venv", "venv", ".trash", ".stversions"}
    for raiz_dir, dirs, files in os.walk(raiz):
        dirs[:] = [d for d in dirs if d not in excluir_dirs]
        for f in files:
            rel = (Path(raiz_dir) / f).relative_to(raiz).as_posix()
            if ".sync-conflict-" in f:
                problemas.append(f"conflicto de sync pendiente: {rel}")
            if f == ".env" or f.startswith(".env.") or f.endswith((".key", ".pem")):
                problemas.append(f"posible secreto en el repositorio: {rel}")

    # 2. Tareas >120 días
    rutas_todo = [raiz / "TODO.md"] + [v / "TODO.md" for v in vaults_de_la_raiz(raiz)]
    res_todo = todo.revisar_ficheros(rutas_todo, max_dias=120)
    for item in res_todo["envejecidas"]:  # type: ignore[union-attr]
        avisos.append(f"TODO >120d ({item['dias']}d): {item['texto']}")

    # 3. CONTEXTO_ACTIVO.md máximo 3 casillas
    ctx_path = raiz / "CONTEXTO_ACTIVO.md"
    if ctx_path.is_file():
        casillas = re.findall(r"^###\s+\d+\.", ctx_path.read_text(encoding="utf-8"), re.M)
        if len(casillas) > 3:
            problemas.append(f"CONTEXTO_ACTIVO.md tiene {len(casillas)} casillas (tope: 3)")

    # 4. memory.md ligero: por encima de 50 KB conviene rotar con memoria.py rotar
    mem_path = raiz / "memory.md"
    if mem_path.is_file():
        mem_kb = mem_path.stat().st_size / 1024
        if mem_kb > 50:
            avisos.append(
                f"memory.md pesa {mem_kb:.1f} KB (>50 KB): rota entradas antiguas con memoria.py rotar"
            )

    estado = "FAIL" if problemas else ("WARN" if avisos else "OK")
    return {
        "estado": estado,
        "resumen": f"{len(problemas)} problema(s), {len(avisos)} aviso(s)",
        "detalles": problemas + avisos,
    }


def _version_changelog(texto: str) -> str | None:
    m = re.search(r"^##\s+\[(\d+\.\d+\.\d+)\]", texto, re.M)
    return m.group(1) if m else None


def _version_presentacion_html(texto: str) -> str | None:
    m = re.search(
        r'<meta\s+name=["\']harness-wiki-version["\']\s+content=["\'](\d+\.\d+\.\d+)["\']',
        texto,
        re.I,
    )
    return m.group(1) if m else None


def _cat_harness(raiz: Path) -> dict[str, Any]:
    probs, _ = check_agents.check_raiz(raiz)
    for v in vaults_de_la_raiz(raiz):
        v_probs, _ = check_agents.check_vault(v)
        for p in v_probs:
            probs.append(f"{v.name}: {p}")

    mem_path = raiz / "memory.md"
    if mem_path.is_file():
        try:
            memoria.parsear_memoria(mem_path.read_text(encoding="utf-8"))
        except ValueError as exc:
            probs.append(f"memory.md: {exc}")

    pres_html = raiz / "presentacion" / "index.html"
    cl_path = raiz / "CHANGELOG.md"
    if pres_html.is_file() and cl_path.is_file():
        ver_cl = _version_changelog(cl_path.read_text(encoding="utf-8", errors="replace"))
        ver_html = _version_presentacion_html(pres_html.read_text(encoding="utf-8", errors="replace"))
        if ver_cl and not ver_html:
            probs.append(
                'presentacion/index.html: falta <meta name="harness-wiki-version" content="X.Y.Z">'
            )
        elif ver_cl and ver_html and ver_html != ver_cl:
            probs.append(
                f"presentacion/index.html está en v{ver_html} pero CHANGELOG.md está en v{ver_cl}: "
                "actualiza la presentación HTML"
            )

    return {
        "estado": "FAIL" if probs else "OK",
        "resumen": f"{len(probs)} problema(s) de estructura",
        "detalles": probs,
    }


def _cat_enlaces(raiz: Path) -> dict[str, Any]:
    vaults = vaults_de_la_raiz(raiz)
    rotos_total = 0
    detalles: list[str] = []
    for v in vaults:
        r = find_broken.escanear_vault(v, validar_anclas=True)
        rotos_total += int(r["total_rotos"])
        for fich, lista in r["rotos"].items():  # type: ignore[union-attr]
            for e in lista:
                detalles.append(f"{v.name}/{fich} -> {e}")
    return {
        "estado": "FAIL" if rotos_total else "OK",
        "resumen": f"{len(vaults)} vault(s), {rotos_total} enlace(s) roto(s)",
        "detalles": detalles[:30],
    }


RUNNERS = {
    "esquema": _cat_esquema,
    "sync": _cat_sync,
    "legacy": _cat_legacy,
    "plantillas": _cat_plantillas,
    "entorno": _cat_entorno,
    "higiene": _cat_higiene,
    "harness": _cat_harness,
    "enlaces": _cat_enlaces,
}


def ejecutar(
    raiz: Path = RAIZ,
    only: list[str] | None = None,
    skip: list[str] | None = None,
) -> dict[str, dict[str, Any]]:
    seleccion = list(CATEGORIAS)
    if only:
        seleccion = [c for c in CATEGORIAS if c in set(only)]
    if skip:
        seleccion = [c for c in seleccion if c not in set(skip)]
    return {cat: RUNNERS[cat](raiz) for cat in seleccion}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Diagnóstico modular del sistema en 8 categorías.")
    ap.add_argument("--only", default="", help="categorías separadas por coma")
    ap.add_argument("--skip", default="", help="categorías a omitir separadas por coma")
    ap.add_argument("--json", action="store_true", help="salida en JSON")
    ap.add_argument("--strict", action="store_true", help="fallar también con estado WARN")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (útil para tests)")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    only = [x.strip() for x in args.only.split(",") if x.strip()] if args.only else None
    skip = [x.strip() for x in args.skip.split(",") if x.strip()] if args.skip else None

    resultados = ejecutar(raiz=raiz, only=only, skip=skip)
    hay_fail = any(r["estado"] == "FAIL" for r in resultados.values())
    hay_warn = any(r["estado"] == "WARN" for r in resultados.values())

    if args.json:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
        return 1 if (hay_fail or (args.strict and hay_warn)) else 0

    iconos = {"OK": "✅", "WARN": "⚠️ ", "FAIL": "❌", "INFO": "ℹ️ "}
    print(f"SISTEMA ({raiz.name}) — {len(resultados)} categorías:")
    for cat, res in resultados.items():
        est = res["estado"]
        print(f"  {iconos.get(est, '·')} {cat:11s} [{est:4s}] {res['resumen']}")
        for det in res["detalles"][:10]:
            print(f"      - {det}")

    if hay_fail or (args.strict and hay_warn):
        print("\nESTADO GLOBAL: CON PROBLEMAS")
        return 1
    print("\nESTADO GLOBAL: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
