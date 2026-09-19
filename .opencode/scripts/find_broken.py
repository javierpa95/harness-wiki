#!/usr/bin/env python3
"""
find_broken.py — Wikilinks rotos dentro de cada vault.

Resuelve [[nota]], [[nota|alias]], [[nota#sección]] y adjuntos por nombre+extensión,
igual que hace Obsidian. Reporta los que no apuntan a ningún fichero del vault.
Uso:
    python .opencode/scripts/find_broken.py             # todos los vaults
    python .opencode/scripts/find_broken.py --vault ejemplo
Solo stdlib. Exit 1 si hay enlaces rotos.
"""
import argparse
import os
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent.parent
SKIP_DIRS = {".obsidian", ".git", ".trash", ".opencode", ".stfolder", ".stversions",
             "node_modules", "__pycache__", "_local", "_no-sync"}
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf",
             ".mp3", ".mp4", ".wav", ".m4a", ".canvas", ".base")
RE_LINK = re.compile(r"\[\[([^\]|#^]+)(?:[#|^][^\]]*)?(?:\|[^\]]*)?\]\]")
RE_FENCED = re.compile(r"```.*?```", re.S)
RE_INLINE = re.compile(r"`[^`\n]*`")


def escanear_vault(vault: Path):
    # Índice de lo enlazable: .md sin extensión + adjuntos con nombre+ext
    enlazable = set()
    ficheros_md = []
    for raiz_dir, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if f.endswith(".md"):
                enlazable.add(f[:-3])
                ficheros_md.append(Path(raiz_dir) / f)
            elif f.lower().endswith(MEDIA_EXT):
                enlazable.add(f)

    rotos, total = {}, 0
    for fp in ficheros_md:
        try:
            texto = fp.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        # Obsidian no resuelve wikilinks dentro de código: fuera bloques y código inline
        texto = RE_FENCED.sub("", RE_INLINE.sub("", texto))
        for m in RE_LINK.finditer(texto):
            total += 1
            destino = m.group(1).strip()
            base = destino[destino.rfind("/") + 1:]  # [[carpeta/nota]] → nota
            if base.lower().endswith(".md"):
                base = base[:-3]
            if destino not in enlazable and base not in enlazable:
                rel = fp.relative_to(vault).as_posix()
                rotos.setdefault(rel, []).append(destino)
    return {"total": total, "rotos": rotos}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default="", help="un vault concreto (carpeta con AGENTS.md)")
    args = ap.parse_args()

    if args.vault:
        vaults = [RAIZ / args.vault]
        if not vaults[0].is_dir():
            print(f"NO EXISTE el vault: {vaults[0]}")
            return 1
    else:
        vaults = sorted(d for d in RAIZ.iterdir()
                        if d.is_dir() and not d.name.startswith(".")
                        and (d / "AGENTS.md").is_file())

    hay_rotos = False
    for v in vaults:
        r = escanear_vault(v)
        print(f"WIKILINKS: {v.name}  ·  {r['total']} enlaces  ·  "
              f"{sum(len(l) for l in r['rotos'].values())} rotos")
        for fichero, enlaces in r["rotos"].items():
            hay_rotos = True
            print(f"  {fichero}")
            for e in enlaces:
                print(f"    -> [[{e}]]")
    return 1 if hay_rotos else 0


if __name__ == "__main__":
    sys.exit(main())
