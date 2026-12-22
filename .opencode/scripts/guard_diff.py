#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""guard_diff.py — scope guard bloqueante para trabajo autónomo por lotes.

Inspecciona el working tree (o un rango `--base <ref>`) y valida que:
  - solo se tocan rutas permitidas por `--allow` (prefijos de carpeta o ficheros exactos);
  - no se borra ni renombra ningún fichero si se pasa `--no-delete`;
  - ningún fichero borra más de N líneas si se pasa `--max-deleted N`;
  - nunca se tocan zonas rojas (aunque estén en `--allow`);
  - con `--allow-moves`, los traslados limpios (-M95%, sin líneas borradas reales) no
    cuentan como borrado, siempre que origen y destino estén en `--allow` y fuera de zonas rojas.

Uso:
    python -B .opencode/scripts/guard_diff.py --allow .opencode/scripts/ [--json]
    python -B .opencode/scripts/guard_diff.py --allow src/ docs/ --max-deleted 20
    python -B .opencode/scripts/guard_diff.py --allow . --base origin/main --no-delete
Solo stdlib. Exit 0 si 0 violaciones; 1 si hay al menos 1 violación.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# Zonas rojas universales: nunca se tocan aunque estén en --allow.
RED_SEGMENTS = ("_claves", "_private", "credentials", "_local", "_no-sync", ".obsidian", ".git")


def _norm(path: str) -> str:
    p = (path or "").replace("\\", "/").strip()
    while p.startswith("./"):
        p = p[2:]
    return p


def _segs(path: str) -> list[str]:
    return [s.casefold() for s in _norm(path).split("/") if s and s != "."]


def _zona_roja(path: str) -> str | None:
    segs = _segs(path)
    if not segs:
        return None
    for bad in RED_SEGMENTS:
        if bad in segs:
            return f"zona roja: {bad}/"
    name = segs[-1]
    if name == ".env" or name.startswith(".env."):
        return "zona roja: .env"
    return None


def _dentro_de_allow(path: str, allow: list[str]) -> bool:
    p = _norm(path).casefold().rstrip("/")
    if not p:
        return False
    for raw in allow:
        entry = _norm(raw).casefold().rstrip("/")
        if not entry:
            continue
        if entry in (".", "*"):
            return True
        if p == entry or p.startswith(entry + "/"):
            return True
    return False


def _git(repo: Path, *args: str) -> str:
    cmd = ["git", "-c", "core.quotepath=false", *args]
    proc = subprocess.run(
        cmd, cwd=str(repo), capture_output=True, text=True,
        encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError((proc.stderr or "").strip() or f"git falló ({proc.returncode})")
    return proc.stdout


def _parsear_estado_porcelain(line: str) -> dict | None:
    if len(line) < 4:
        return None
    xy = line[:2]
    rest = line[3:]
    orig = None
    if " -> " in rest:
        orig, path = rest.split(" -> ", 1)
        path, orig = path.strip(), orig.strip()
    else:
        path = rest.strip()
    for attr in ("path", "orig"):
        val = path if attr == "path" else orig
        if val and len(val) >= 2 and val[0] == '"' and val[-1] == '"':
            val = val[1:-1]
        if attr == "path":
            path = val
        else:
            orig = val
    return {"path": path, "orig": orig, "status": xy.strip()}


def _parsear_name_status(out: str) -> list[dict]:
    cambios: list[dict] = []
    for line in out.splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        st = parts[0].strip()
        if st[:1] in ("R", "C") and len(parts) >= 3:
            cambios.append({"path": parts[2].strip(), "orig": parts[1].strip(), "status": st})
        else:
            cambios.append({"path": parts[-1].strip(), "orig": None, "status": st})
    return cambios


def _untracked(repo: Path) -> list[dict]:
    return [
        {"path": p.strip(), "orig": None, "status": "??"}
        for p in _git(repo, "ls-files", "--others", "--exclude-standard").splitlines()
        if p.strip()
    ]


def _cambios(repo: Path, base: str | None, detectar_renames: bool = False) -> list[dict]:
    if base:
        if detectar_renames:
            cambios = _parsear_name_status(
                _git(repo, "diff", "-M95%", "--name-status", base)
            )
        else:
            cambios = _parsear_name_status(
                _git(repo, "diff", "--name-status", "--no-renames", base)
            )
        return cambios + _untracked(repo)
    if detectar_renames:
        try:
            cambios = _parsear_name_status(
                _git(repo, "diff", "-M95%", "--name-status", "HEAD")
            )
            return cambios + _untracked(repo)
        except RuntimeError:
            pass
    cambios = []
    for line in _git(repo, "status", "--porcelain", "-uall").splitlines():
        if not line.strip():
            continue
        entry = _parsear_estado_porcelain(line)
        if entry and entry["path"]:
            cambios.append(entry)
    return cambios


def _parsear_numstat(out: str, destino: dict[str, int]) -> None:
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        deleted = parts[1].strip()
        path = parts[-1].strip()
        if " => " in path:
            path = path.split(" => ")[-1].strip().strip("{}")
        try:
            n = 0 if deleted == "-" else int(deleted)
        except ValueError:
            n = 0
        key = _norm(path)
        destino[key] = destino.get(key, 0) + n


def _borrados(repo: Path, base: str | None) -> dict[str, int]:
    borrados: dict[str, int] = {}
    if base:
        _parsear_numstat(_git(repo, "diff", "--numstat", "--no-renames", base), borrados)
        return borrados
    try:
        _parsear_numstat(_git(repo, "diff", "--numstat", "--no-renames", "HEAD"), borrados)
        return borrados
    except RuntimeError:
        pass
    for extra in ((), ("--cached",)):
        _parsear_numstat(_git(repo, "diff", "--numstat", "--no-renames", *extra), borrados)
    return borrados


def _parsear_numstat_z(out: str) -> list[dict]:
    entries: list[dict] = []
    tokens = out.split("\0")
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if not tok:
            i += 1
            continue
        parts = tok.split("\t")
        if len(parts) < 2:
            i += 1
            continue
        try:
            added = 0 if parts[0].strip() == "-" else int(parts[0].strip())
            deleted = 0 if parts[1].strip() == "-" else int(parts[1].strip())
        except ValueError:
            i += 1
            continue
        rest = parts[2] if len(parts) > 2 else ""
        if rest:
            entries.append({"added": added, "deleted": deleted, "path": _norm(rest), "orig": None})
            i += 1
        else:
            old = tokens[i + 1] if i + 1 < len(tokens) else ""
            new = tokens[i + 2] if i + 2 < len(tokens) else ""
            entries.append({"added": added, "deleted": deleted, "path": _norm(new), "orig": _norm(old)})
            i += 3
    return entries


def _renames_y_borrados(repo: Path, base: str | None) -> tuple[dict[str, dict], dict[str, int]]:
    if base:
        refs: list[tuple[str, ...]] = [(base,)]
    else:
        try:
            _git(repo, "rev-parse", "--verify", "HEAD")
            refs = [("HEAD",)]
        except RuntimeError:
            refs = [(), ("--cached",)]
    renames: dict[str, dict] = {}
    borrados: dict[str, int] = {}
    for ref_args in refs:
        for c in _parsear_name_status(_git(repo, "diff", "-M95%", "--name-status", *ref_args)):
            st = c["status"]
            if not c["orig"] or st[:1] not in ("R", "C"):
                continue
            old, new = _norm(c["orig"]), _norm(c["path"])
            sim = int(st[1:]) if st[1:].isdigit() else None
            renames[old] = {"destino": new, "similitud": sim, "borradas": 0}
        for e in _parsear_numstat_z(_git(repo, "diff", "-M95%", "--numstat", "-z", *ref_args)):
            if e["orig"]:
                info = renames.setdefault(
                    e["orig"], {"destino": e["path"], "similitud": None, "borradas": 0}
                )
                info["borradas"] += e["deleted"]
            borrados[e["path"]] = borrados.get(e["path"], 0) + e["deleted"]
    return renames, borrados


def evaluar(
    repo: Path,
    allow: list[str],
    no_delete: bool = False,
    max_deleted: int | None = None,
    base: str | None = None,
    allow_moves: bool = False,
) -> dict:
    violaciones: list[dict] = []
    vistos: set[tuple[str, str]] = set()

    def add(tipo: str, ruta: str, detalle: str) -> None:
        clave = (tipo, ruta.casefold())
        if clave in vistos:
            return
        vistos.add(clave)
        violaciones.append({"tipo": tipo, "ruta": ruta, "detalle": detalle})

    try:
        cambios = _cambios(repo, base, detectar_renames=allow_moves)
        if allow_moves:
            renames, borrados = _renames_y_borrados(repo, base)
        else:
            renames, borrados = {}, _borrados(repo, base)
    except (RuntimeError, OSError) as exc:
        return {
            "ok": False,
            "violaciones": [{"tipo": "git_error", "ruta": "", "detalle": str(exc)}],
            "ficheros_tocados": [],
            "borrados_lineas": {},
        }

    def movido_limpio(old_norm: str, new_norm: str) -> bool:
        info = renames.get(old_norm)
        if not info or info["destino"] != new_norm or info["borradas"] != 0:
            return False
        for r in (old_norm, new_norm):
            if _zona_roja(r) is not None or not _dentro_de_allow(r, allow):
                return False
        return True

    tocados: set[str] = set()
    for c in cambios:
        status = c.get("status") or ""
        rutas = [c["path"]] + ([c["orig"]] if c.get("orig") else [])
        for ruta in rutas:
            rn = _norm(ruta)
            if not rn:
                continue
            tocados.add(rn)
            motivo = _zona_roja(rn)
            if motivo:
                add("zona_roja", rn, motivo)
                continue
            if not _dentro_de_allow(rn, allow):
                add("fuera_de_allow", rn, f"ruta fuera de --allow ({', '.join(allow) or 'sin --allow'})")
        if no_delete:
            st = status.replace(" ", "").upper()
            amparado = bool(allow_moves and c.get("orig") and movido_limpio(_norm(c["orig"]), _norm(c["path"])))
            if not amparado:
                if "D" in st:
                    add("borrado", c["path"], "--no-delete: fichero borrado")
                elif "R" in st:
                    add("borrado", c["path"], "--no-delete: fichero renombrado")

    for ruta, n in sorted(borrados.items()):
        if max_deleted is not None and n > max_deleted:
            add("borrado_excesivo", ruta, f"--max-deleted {max_deleted}: borra {n} líneas")

    violaciones.sort(key=lambda v: (v["tipo"], v["ruta"].casefold()))
    resultado = {
        "ok": len(violaciones) == 0,
        "violaciones": violaciones,
        "ficheros_tocados": sorted(tocados, key=str.casefold),
        "borrados_lineas": {k: borrados[k] for k in sorted(borrados, key=str.casefold)},
    }
    if allow_moves:
        resultado["movidos"] = [
            {"origen": old, "destino": renames[old]["destino"]}
            for old in sorted(renames, key=str.casefold)
        ]
    return resultado


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Scope guard bloqueante para diffs.")
    ap.add_argument("--allow", action="append", nargs="+", default=[],
                    help="rutas permitidas (prefijos o ficheros exactos); repetible")
    ap.add_argument("--no-delete", action="store_true",
                    help="rechaza ficheros borrados o renombrados (salvo traslados limpios con --allow-moves)")
    ap.add_argument("--allow-moves", action="store_true",
                    help="permite traslados limpios (-M95% sin líneas borradas) dentro de --allow")
    ap.add_argument("--max-deleted", type=int, default=None,
                    help="rechaza si un fichero borra más de N líneas")
    ap.add_argument("--base", default="", help="compara contra esta ref en vez del working tree")
    ap.add_argument("--repo", default=".", help="raíz del repo git (por defecto: cwd)")
    ap.add_argument("--json", action="store_true", help="salida JSON estructurada")
    args = ap.parse_args(argv)

    allow = [p for group in args.allow for p in group]
    if not allow:
        ap.error("--allow es obligatorio (ej: --allow .opencode/scripts/)")

    res = evaluar(
        Path(args.repo).resolve(), allow,
        no_delete=args.no_delete, max_deleted=args.max_deleted,
        base=args.base or None, allow_moves=args.allow_moves,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        if res["ok"]:
            print(f"GUARD_DIFF: OK · {len(res['ficheros_tocados'])} fichero(s) tocado(s)")
        else:
            print(f"GUARD_DIFF: {len(res['violaciones'])} violación(es)")
            for v in res["violaciones"]:
                print(f"  - {v['tipo']} {v['ruta']}: {v['detalle']}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
