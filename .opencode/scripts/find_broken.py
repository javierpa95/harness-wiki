#!/usr/bin/env python3
"""
find_broken.py v2 — Detector de enlaces rotos (wikilinks, adjuntos, anclas # y Markdown local).

Soporta:
  - Wikilinks y embeds: [[nota]], [[nota|alias]], [[nota#Sección]], [[#Sección]],
    [[carpeta/nota]], [[carpeta\\nota]], ![[adjunto.png]]
  - Enlaces Markdown locales: [texto](ruta/archivo.md#ancla) (ignora http/https/mailto/obsidian)
  - Validación de anclas #encabezado (desactivable con --no-anchors)
  - Normalización de separadores Windows (\\) y POSIX (/)

Uso:
    python .opencode/scripts/find_broken.py
    python .opencode/scripts/find_broken.py --vault ejemplo
    python .opencode/scripts/find_broken.py --json
Solo stdlib. Exit 1 si hay enlaces rotos.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import RAIZ, SKIP_DIRS, vaults_de_la_raiz  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

MEDIA_EXT = (
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".pdf",
    ".mp3",
    ".mp4",
    ".wav",
    ".m4a",
    ".canvas",
    ".base",
    ".csv",
    ".json",
)

RE_WIKILINK = re.compile(r"!?\[\[([^\]]+)\]\]")
RE_MD_LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
RE_HEADING = re.compile(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", re.M)
RE_FENCED = re.compile(r"```.*?```", re.S)
RE_INLINE = re.compile(r"`[^`\n]*`")


def _limpiar_codigo(texto: str) -> str:
    return RE_FENCED.sub("", RE_INLINE.sub("", texto))


def _norm_ancla(texto: str) -> str:
    """Normaliza un título/ancla para tolerar acentos, emojis y guiones (Obsidian/GitHub)."""
    s = unquote(texto).strip().lower()
    s = unicodedata.normalize("NFKD", s)
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    s = re.sub(r"[\s-]+", "-", s).strip("-")
    return s


def _extraer_anclas(texto: str) -> set[str]:
    anclas: set[str] = set()
    limpio = _limpiar_codigo(texto)
    for m in RE_HEADING.finditer(limpio):
        raw = m.group(1).strip()
        anclas.add(raw.lower())
        anclas.add(_norm_ancla(raw))
    return anclas


def escanear_vault(vault: Path, validar_anclas: bool = True) -> dict[str, object]:
    """Escanea wikilinks, adjuntos, anclas # y enlaces Markdown locales de un vault."""
    por_stem: dict[str, list[Path]] = {}
    por_rel_sin_ext: dict[str, Path] = {}
    por_rel_con_ext: dict[str, Path] = {}
    adjuntos_por_nombre: dict[str, list[Path]] = {}
    ficheros_md: list[Path] = []

    for raiz_dir, dirs, files in os.walk(vault):
        dirs[:] = [d for d in sorted(dirs) if d not in SKIP_DIRS and not d.startswith(".")]
        for f in sorted(files):
            fp = Path(raiz_dir) / f
            rel = fp.relative_to(vault).as_posix()
            por_rel_con_ext[rel.lower()] = fp
            if f.endswith(".md"):
                ficheros_md.append(fp)
                stem = f[:-3].lower()
                por_stem.setdefault(stem, []).append(fp)
                por_rel_sin_ext[rel[:-3].lower()] = fp
            elif f.lower().endswith(MEDIA_EXT):
                adjuntos_por_nombre.setdefault(f.lower(), []).append(fp)

    cache_anclas: dict[Path, set[str]] = {}

    def obtener_anclas(fp: Path) -> set[str]:
        if fp not in cache_anclas:
            try:
                cache_anclas[fp] = _extraer_anclas(fp.read_text(encoding="utf-8", errors="replace"))
            except OSError:
                cache_anclas[fp] = set()
        return cache_anclas[fp]

    def resolver_destino(raw_target: str, origen: Path) -> Path | None:
        t = unquote(raw_target).strip().replace("\\", "/")
        if not t:
            return origen
        t_clean = t.lstrip("./")
        t_low = t_clean.lower()

        # 1. Ruta relativa desde el fichero origen (típico en enlaces Markdown)
        cand = (origen.parent / t).resolve()
        try:
            cand.relative_to(vault.resolve())
            if cand.is_file():
                return cand
            if not cand.suffix and cand.with_suffix(".md").is_file():
                return cand.with_suffix(".md")
        except ValueError:
            pass

        # 2. Ruta relativa desde la raíz del vault
        if t_low in por_rel_con_ext:
            return por_rel_con_ext[t_low]
        if t_low in por_rel_sin_ext:
            return por_rel_sin_ext[t_low]
        if t_low.endswith(".md") and t_low[:-3] in por_rel_sin_ext:
            return por_rel_sin_ext[t_low[:-3]]

        # 3. Resolución por nombre corto estilo Obsidian
        base = t_low.rsplit("/", 1)[-1]
        if base.endswith(".md"):
            base_no_ext = base[:-3]
            if base_no_ext in por_stem:
                return por_stem[base_no_ext][0]
        if base in por_stem:
            return por_stem[base][0]
        if base in adjuntos_por_nombre:
            return adjuntos_por_nombre[base][0]
        return None

    rotos: dict[str, list[str]] = {}
    total = 0

    for fp in ficheros_md:
        try:
            texto = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        limpio = _limpiar_codigo(texto)
        rel_origen = fp.relative_to(vault).as_posix()

        # --- Wikilinks y embeds ---
        for m in RE_WIKILINK.finditer(limpio):
            total += 1
            raw = m.group(1).strip()
            sin_alias = raw.split("|", 1)[0].strip()
            if "#" in sin_alias:
                destino_str, ancla = sin_alias.split("#", 1)
            else:
                destino_str, ancla = sin_alias, ""

            destino_fp = resolver_destino(destino_str, fp)
            if destino_fp is None:
                rotos.setdefault(rel_origen, []).append(f"[[{sin_alias}]]")
                continue

            if validar_anclas and ancla and not ancla.startswith("^") and destino_fp.suffix == ".md":
                anclas = obtener_anclas(destino_fp)
                if ancla.lower() not in anclas and _norm_ancla(ancla) not in anclas:
                    rotos.setdefault(rel_origen, []).append(
                        f"[[{sin_alias}]] (ancla '#{ancla}' no encontrada)"
                    )

        # --- Enlaces Markdown locales ---
        for m in RE_MD_LINK.finditer(limpio):
            url = m.group(1).strip().strip("<>")
            if not url or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url):
                continue  # externo (http, https, mailto, file, obsidian...)
            total += 1
            if "#" in url:
                destino_str, ancla = url.split("#", 1)
            else:
                destino_str, ancla = url, ""

            destino_fp = resolver_destino(destino_str, fp)
            if destino_fp is None:
                rotos.setdefault(rel_origen, []).append(f"({url})")
                continue

            if validar_anclas and ancla and not ancla.startswith("^") and destino_fp.suffix == ".md":
                anclas = obtener_anclas(destino_fp)
                if ancla.lower() not in anclas and _norm_ancla(ancla) not in anclas:
                    rotos.setdefault(rel_origen, []).append(
                        f"({url}) (ancla '#{ancla}' no encontrada)"
                    )

    return {
        "vault": vault.name,
        "total": total,
        "total_rotos": sum(len(v) for v in rotos.values()),
        "rotos": rotos,
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Detector de enlaces rotos v2 (wikilinks, adjuntos, anclas).")
    ap.add_argument("--vault", default="", help="un vault concreto (carpeta con AGENTS.md)")
    ap.add_argument("--no-anchors", action="store_true", help="no validar anclas #encabezado")
    ap.add_argument("--json", action="store_true", help="salida en JSON")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (útil para tests)")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    if args.vault:
        vaults = [raiz / args.vault]
        if not vaults[0].is_dir():
            print(f"NO EXISTE el vault: {vaults[0]}")
            return 1
    else:
        vaults = vaults_de_la_raiz(raiz)

    resultados = [escanear_vault(v, validar_anclas=not args.no_anchors) for v in vaults]
    hay_rotos = any(int(r["total_rotos"]) > 0 for r in resultados)

    if args.json:
        print(json.dumps(resultados, ensure_ascii=False, indent=2))
        return 1 if hay_rotos else 0

    for r in resultados:
        print(f"WIKILINKS: {r['vault']}  ·  {r['total']} enlaces  ·  {r['total_rotos']} rotos")
        for fichero, enlaces in r["rotos"].items():  # type: ignore[union-attr]
            print(f"  {fichero}")
            for e in enlaces:
                print(f"    -> {e}")
    return 1 if hay_rotos else 0


if __name__ == "__main__":
    sys.exit(main())
