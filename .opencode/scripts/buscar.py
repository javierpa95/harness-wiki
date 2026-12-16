#!/usr/bin/env python3
"""
buscar.py — Búsqueda local FTS5 (SQLite stdlib) + grafo de wikilinks.

Exclusiones parametrizadas desde config.json -> "busqueda".
Caché local en .opencode/state/indice_busqueda.sqlite (fuera de Git).

Uso:
    python .opencode/scripts/buscar.py "wikilinks"
    python .opencode/scripts/buscar.py "esquema" --vault ejemplo --limit 10
    python .opencode/scripts/buscar.py --grafo una-nota-de-muestra
    python .opencode/scripts/buscar.py --huecos
    python .opencode/scripts/buscar.py --reindex

Solo stdlib.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import (  # noqa: E402
    INFRA_NAMES,
    RAIZ,
    SKIP_DIRS,
    cargar_config,
    parse_frontmatter,
    vaults_de_la_raiz,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_WIKILINK = re.compile(r"!?\[\[([^\]|#^]+)(?:[#|^][^\]]*)?(?:\|[^\]]*)?\]\]")
RE_FENCED = re.compile(r"```.*?```", re.S)
RE_INLINE = re.compile(r"`[^`\n]*`")


def _exclusiones(cfg: dict[str, Any]) -> tuple[set[str], set[str]]:
    busq = cfg.get("busqueda", {})
    dirs = set(SKIP_DIRS) | set(busq.get("excluir_dirs", []))
    archivos = set(busq.get("excluir_archivos", []))
    return dirs, archivos


def _db_path(raiz: Path) -> Path:
    return raiz / ".opencode" / "state" / "indice_busqueda.sqlite"


def _sin_tildes(texto: str) -> str:
    """Minúsculas y sin diacríticos (coherente con FTS5 unicode61 remove_diacritics)."""
    descompuesto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in descompuesto if not unicodedata.combining(c)).lower()


def _extraer_enlaces(texto: str) -> list[str]:
    limpio = RE_FENCED.sub("", RE_INLINE.sub("", texto))
    destinos: list[str] = []
    for m in RE_WIKILINK.finditer(limpio):
        raw = m.group(1).strip()
        # En tablas Markdown de Obsidian el alias se escapa como `\|`: no forma parte del destino.
        if raw.endswith("\\"):
            raw = raw[:-1]
        raw = raw.replace("\\", "/")
        base = raw.rsplit("/", 1)[-1]
        if base.lower().endswith(".md"):
            base = base[:-3]
        if base:
            destinos.append(base)
    return list(dict.fromkeys(destinos))


def recolectar_notas(raiz: Path = RAIZ) -> list[dict[str, Any]]:
    """Recorre todos los vaults respetando exclusiones de config.json."""
    cfg = cargar_config(raiz)
    excl_dirs, excl_archivos = _exclusiones(cfg)
    notas: list[dict[str, Any]] = []

    for vault in vaults_de_la_raiz(raiz):
        for dirpath, dirs, files in os.walk(vault):
            dirs[:] = [d for d in sorted(dirs) if d not in excl_dirs and not d.startswith(".")]
            for f in sorted(files):
                if not f.endswith(".md") or f in excl_archivos:
                    continue
                fp = Path(dirpath) / f
                rel = fp.relative_to(raiz).as_posix()
                try:
                    texto = fp.read_text(encoding="utf-8", errors="replace")
                    mtime = fp.stat().st_mtime
                except OSError:
                    continue
                datos, cuerpo, _ = parse_frontmatter(texto)
                datos = datos or {}
                titulo = str(datos.get("title") or fp.stem)
                tipo = str(datos.get("tipo") or ("infra" if f in INFRA_NAMES else ""))
                tags = datos.get("tags", [])
                if isinstance(tags, list):
                    tags_str = " ".join(str(t) for t in tags)
                else:
                    tags_str = str(tags)
                notas.append({
                    "ruta": rel,
                    "vault": vault.name,
                    "stem": fp.stem,
                    "titulo": titulo,
                    "tipo": tipo,
                    "tags": tags_str,
                    "es_infra": f in INFRA_NAMES,
                    "mtime": mtime,
                    "cuerpo": cuerpo,
                    "enlaces": _extraer_enlaces(cuerpo),
                })
    return notas


def construir_indice(raiz: Path = RAIZ) -> dict[str, Any]:
    """Reconstruye el índice SQLite FTS5 + tabla de aristas del grafo."""
    notas = recolectar_notas(raiz)
    db = _db_path(raiz)
    db.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(str(db))
    try:
        cur = conn.cursor()
        cur.executescript(
            """
            DROP TABLE IF EXISTS notas_meta;
            DROP TABLE IF EXISTS notas_fts;
            DROP TABLE IF EXISTS enlaces;

            CREATE TABLE notas_meta (
                ruta TEXT PRIMARY KEY,
                vault TEXT NOT NULL,
                stem TEXT NOT NULL,
                titulo TEXT NOT NULL,
                tipo TEXT NOT NULL,
                tags TEXT NOT NULL,
                es_infra INTEGER NOT NULL,
                mtime REAL NOT NULL
            );

            CREATE VIRTUAL TABLE notas_fts USING fts5(
                ruta UNINDEXED,
                vault UNINDEXED,
                titulo,
                tags,
                cuerpo,
                tokenize='unicode61 remove_diacritics 2'
            );

            CREATE TABLE enlaces (
                origen_ruta TEXT NOT NULL,
                destino_stem TEXT NOT NULL
            );
            """
        )

        for n in notas:
            cur.execute(
                "INSERT INTO notas_meta VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (
                    n["ruta"],
                    n["vault"],
                    n["stem"],
                    n["titulo"],
                    n["tipo"],
                    n["tags"],
                    1 if n["es_infra"] else 0,
                    n["mtime"],
                ),
            )
            cur.execute(
                "INSERT INTO notas_fts (ruta, vault, titulo, tags, cuerpo) VALUES (?, ?, ?, ?, ?)",
                (n["ruta"], n["vault"], n["titulo"], n["tags"], n["cuerpo"]),
            )
            for dest in n["enlaces"]:
                cur.execute("INSERT INTO enlaces VALUES (?, ?)", (n["ruta"], dest))
        conn.commit()
    finally:
        conn.close()
    return {"notas": len(notas), "db": str(db)}


def asegurar_indice(raiz: Path = RAIZ, forzar: bool = False) -> Path:
    db = _db_path(raiz)
    if forzar or not db.is_file():
        construir_indice(raiz)
        return db
    # Comprobar si algún .md de los vaults cambió más recientemente que el índice
    db_mtime = db.stat().st_mtime
    cfg = cargar_config(raiz)
    excl_dirs, excl_archivos = _exclusiones(cfg)
    for vault in vaults_de_la_raiz(raiz):
        for dirpath, dirs, files in os.walk(vault):
            dirs[:] = [d for d in dirs if d not in excl_dirs and not d.startswith(".")]
            for f in files:
                if f.endswith(".md") and f not in excl_archivos:
                    if (Path(dirpath) / f).stat().st_mtime > db_mtime:
                        construir_indice(raiz)
                        return db
    return db


def buscar_fts(
    consulta: str,
    raiz: Path = RAIZ,
    vault: str = "",
    tipo: str = "",
    limit: int = 10,
    forzar_reindex: bool = False,
) -> list[dict[str, Any]]:
    db = asegurar_indice(raiz, forzar=forzar_reindex)
    tokens = [
        re.sub(r'["\'*]', "", t)
        for t in _sin_tildes(consulta).strip().split()
        if t.strip()
    ]
    if not tokens:
        return []
    fts_query = " AND ".join(f'"{t}"*' for t in tokens)

    conn = sqlite3.connect(str(db))
    conn.row_factory = sqlite3.Row
    try:
        sql = """
            SELECT
                m.ruta,
                m.vault,
                m.titulo,
                m.tipo,
                m.tags,
                snippet(notas_fts, 4, '[', ']', '…', 18) AS fragmento,
                bm25(notas_fts) AS score
            FROM notas_fts
            JOIN notas_meta m ON m.ruta = notas_fts.ruta
            WHERE notas_fts MATCH ?
        """
        params: list[Any] = [fts_query]
        if vault:
            sql += " AND m.vault = ?"
            params.append(vault)
        if tipo:
            sql += " AND m.tipo = ?"
            params.append(tipo)
        sql += " ORDER BY score LIMIT ?"
        params.append(limit)
        rows = conn.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def grafo_nota(objetivo: str, raiz: Path = RAIZ) -> dict[str, Any]:
    db = asegurar_indice(raiz)
    obj_clean = objetivo.strip().replace("\\", "/")
    stem_clean = obj_clean.rsplit("/", 1)[-1]
    if stem_clean.lower().endswith(".md"):
        stem_clean = stem_clean[:-3]

    conn = sqlite3.connect(str(db))
    conn.row_factory = sqlite3.Row
    try:
        meta = conn.execute(
            "SELECT * FROM notas_meta WHERE ruta = ? OR lower(stem) = lower(?) LIMIT 1",
            (obj_clean, stem_clean),
        ).fetchone()
        if not meta:
            return {"encontrada": False, "objetivo": objetivo, "entrantes": [], "salientes": []}

        ruta = meta["ruta"]
        stem = meta["stem"]
        salientes = [
            r["destino_stem"]
            for r in conn.execute("SELECT destino_stem FROM enlaces WHERE origen_ruta = ?", (ruta,))
        ]
        entrantes = [
            r["origen_ruta"]
            for r in conn.execute(
                "SELECT origen_ruta FROM enlaces WHERE lower(destino_stem) = lower(?)",
                (stem,),
            )
            if r["origen_ruta"] != ruta
        ]
        return {
            "encontrada": True,
            "ruta": ruta,
            "vault": meta["vault"],
            "titulo": meta["titulo"],
            "tipo": meta["tipo"],
            "entrantes": sorted(set(entrantes)),
            "salientes": sorted(set(salientes)),
        }
    finally:
        conn.close()


def analizar_huecos(raiz: Path = RAIZ, vault: str = "") -> dict[str, Any]:
    db = asegurar_indice(raiz)
    conn = sqlite3.connect(str(db))
    conn.row_factory = sqlite3.Row
    try:
        where = "WHERE es_infra = 0"
        params: list[Any] = []
        if vault:
            where += " AND vault = ?"
            params.append(vault)
        notas = conn.execute(f"SELECT ruta, stem, vault, titulo FROM notas_meta {where}", params).fetchall()
        enlaces_rows = conn.execute("SELECT origen_ruta, destino_stem FROM enlaces").fetchall()

        salientes_por_ruta: dict[str, set[str]] = {}
        entrantes_por_stem: dict[str, set[str]] = {}
        for r in enlaces_rows:
            salientes_por_ruta.setdefault(r["origen_ruta"], set()).add(r["destino_stem"].lower())
            entrantes_por_stem.setdefault(r["destino_stem"].lower(), set()).add(r["origen_ruta"])

        huerfanas = []
        sin_salientes = []
        for n in notas:
            entr = entrantes_por_stem.get(n["stem"].lower(), set()) - {n["ruta"]}
            sali = salientes_por_ruta.get(n["ruta"], set())
            if not entr:
                huerfanas.append(n["ruta"])
            if not sali:
                sin_salientes.append(n["ruta"])

        return {
            "notas_contenido": len(notas),
            "huerfanas": sorted(huerfanas),
            "sin_salientes": sorted(sin_salientes),
        }
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Búsqueda FTS5 + grafo local de wikilinks.")
    ap.add_argument("consulta", nargs="?", default="", help="texto a buscar con FTS5")
    ap.add_argument("--vault", default="", help="filtrar por vault")
    ap.add_argument("--tipo", default="", help="filtrar por tipo de nota")
    ap.add_argument("--limit", type=int, default=10, help="máximo de resultados")
    ap.add_argument("--grafo", default="", help="mostrar entrantes/salientes de una nota")
    ap.add_argument("--huecos", action="store_true", help="listar huérfanas y notas sin salientes")
    ap.add_argument("--reindex", action="store_true", help="forzar reconstrucción del índice FTS5")
    ap.add_argument("--json", action="store_true", help="salida JSON")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (tests)")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ

    if args.reindex:
        info = construir_indice(raiz)
        if not (args.consulta or args.grafo or args.huecos):
            if args.json:
                print(json.dumps(info, ensure_ascii=False, indent=2))
            else:
                print(f"INDICE OK: {info['notas']} notas indexadas en {info['db']}")
            return 0

    if args.grafo:
        res = grafo_nota(args.grafo, raiz=raiz)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        elif not res["encontrada"]:
            print(f"No se encontró la nota: {args.grafo}")
            return 1
        else:
            print(f"GRAFO: {res['ruta']} ({res['tipo']})")
            print(f"  Entrantes ({len(res['entrantes'])}): {', '.join(res['entrantes']) or '—'}")
            print(f"  Salientes ({len(res['salientes'])}): {', '.join(res['salientes']) or '—'}")
        return 0 if res["encontrada"] else 1

    if args.huecos:
        res = analizar_huecos(raiz=raiz, vault=args.vault)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(
                f"HUECOS: {res['notas_contenido']} notas · "
                f"{len(res['huerfanas'])} huérfanas · {len(res['sin_salientes'])} sin salientes"
            )
            if res["huerfanas"]:
                print("  Huérfanas: " + ", ".join(res["huerfanas"][:20]))
            if res["sin_salientes"]:
                print("  Sin salientes: " + ", ".join(res["sin_salientes"][:20]))
        return 0

    if not args.consulta:
        ap.print_help()
        return 1

    hits = buscar_fts(
        args.consulta,
        raiz=raiz,
        vault=args.vault,
        tipo=args.tipo,
        limit=args.limit,
        forzar_reindex=False,
    )
    if args.json:
        print(json.dumps(hits, ensure_ascii=False, indent=2))
        return 0

    print(f"BUSCAR '{args.consulta}': {len(hits)} resultado(s)")
    for h in hits:
        print(f"  - {h['ruta']} [{h['tipo']}] — {h['titulo']}")
        if h["fragmento"]:
            print(f"      {h['fragmento'].replace(chr(10), ' ')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
