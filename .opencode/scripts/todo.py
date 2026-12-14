#!/usr/bin/env python3
"""
todo.py — Gestión determinista de TODO.md (raíz y vaults) con caducidad >120 días.

Uso:
    python .opencode/scripts/todo.py --list
    python .opencode/scripts/todo.py --add "Revisar plantillas" --ambito harness
    python .opencode/scripts/todo.py --done "Revisar plantillas"
    python .opencode/scripts/todo.py --check              # raíz + todos los vaults (>120 días)
    python .opencode/scripts/todo.py --vault ejemplo --add "Escribir segunda nota"

Solo stdlib. Exit 1 en --check si hay tareas envejecidas (>120 días).
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import RAIZ, vaults_de_la_raiz  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RE_ABIERTA = re.compile(r"^- \[ \]\s*(?:\[(\d{4}-\d{2}-\d{2})\]\s*)?(.+)$")
RE_COMPLETADA = re.compile(r"^- \[[xX]\]\s*(.+)$")


def _parsear_tareas(texto: str) -> tuple[list[dict[str, object]], list[str]]:
    abiertas: list[dict[str, object]] = []
    completadas: list[str] = []
    en_codigo = False
    for idx, linea in enumerate(texto.replace("\r\n", "\n").splitlines()):
        stripped = linea.strip()
        if stripped.startswith("```"):
            en_codigo = not en_codigo
            continue
        if en_codigo:
            continue
        m = RE_ABIERTA.match(stripped)
        if m:
            f_str = m.group(1)
            abiertas.append({
                "linea_idx": idx,
                "fecha": f_str or "",
                "texto": m.group(2).strip(),
                "raw": linea,
            })
        elif RE_COMPLETADA.match(stripped):
            completadas.append(stripped)
    return abiertas, completadas


def _antiguedad_dias(fecha_str: str, hoy: date) -> int | None:
    if not fecha_str:
        return None
    try:
        return (hoy - date.fromisoformat(fecha_str)).days
    except ValueError:
        return None


def agregar_tarea(todo_path: Path, texto: str, ambito: str = "", hoy: date | None = None) -> str:
    hoy = hoy or date.today()
    sufijo = f" (#{ambito.lstrip('#')})" if ambito else ""
    nueva = f"- [ ] [{hoy.isoformat()}] {texto.strip()}{sufijo}"

    contenido = todo_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    lineas = contenido.splitlines()

    idx_activas = next((i for i, l in enumerate(lineas) if l.strip() == "## Activas"), None)
    if idx_activas is None:
        lineas.extend(["", "## Activas", "", nueva])
    else:
        fin_sec = len(lineas)
        for j in range(idx_activas + 1, len(lineas)):
            if lineas[j].startswith("## "):
                fin_sec = j
                break
        # Eliminar placeholder vacío si existe
        bloque = [l for l in lineas[idx_activas + 1 : fin_sec] if not l.strip().startswith("_Sin tareas")]
        while bloque and bloque[-1].strip() == "":
            bloque.pop()
        if not bloque:
            bloque = ["", nueva, ""]
        else:
            bloque.append(nueva)
            bloque.append("")
        lineas = lineas[: idx_activas + 1] + bloque + lineas[fin_sec:]

    todo_path.write_text("\n".join(lineas).rstrip("\n") + "\n", encoding="utf-8")
    return nueva


def completar_tarea(todo_path: Path, query: str, hoy: date | None = None) -> str | None:
    hoy = hoy or date.today()
    contenido = todo_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    lineas = contenido.splitlines()
    abiertas, _ = _parsear_tareas(contenido)

    objetivo = None
    if query.isdigit():
        pos = int(query) - 1
        if 0 <= pos < len(abiertas):
            objetivo = abiertas[pos]
    else:
        q_low = query.lower()
        for t in abiertas:
            if q_low in str(t["texto"]).lower():
                objetivo = t
                break

    if objetivo is None:
        return None

    idx_orig = int(objetivo["linea_idx"])
    linea_orig = lineas.pop(idx_orig).strip()
    linea_hecha = re.sub(r"^- \[ \]", "- [x]", linea_orig) + f" (hecho {hoy.isoformat()})"

    idx_comp = next((i for i, l in enumerate(lineas) if l.strip() == "## Completadas"), None)
    if idx_comp is None:
        lineas.extend(["", "## Completadas", "", linea_hecha])
    else:
        fin_sec = len(lineas)
        for j in range(idx_comp + 1, len(lineas)):
            if lineas[j].startswith("## "):
                fin_sec = j
                break
        bloque = [
            l for l in lineas[idx_comp + 1 : fin_sec] if not l.strip().startswith("_Sin tareas")
        ]
        while bloque and bloque[-1].strip() == "":
            bloque.pop()
        if not bloque:
            bloque = ["", linea_hecha, ""]
        else:
            bloque.append(linea_hecha)
            bloque.append("")
        lineas = lineas[: idx_comp + 1] + bloque + lineas[fin_sec:]

    todo_path.write_text("\n".join(lineas).rstrip("\n") + "\n", encoding="utf-8")
    return linea_hecha


def revisar_ficheros(rutas: list[Path], max_dias: int = 120, hoy: date | None = None) -> dict[str, object]:
    hoy = hoy or date.today()
    envejecidas: list[dict[str, object]] = []
    sin_fecha: list[dict[str, object]] = []
    total_abiertas = 0
    total_completadas = 0

    for fp in rutas:
        if not fp.is_file():
            continue
        abiertas, completadas = _parsear_tareas(fp.read_text(encoding="utf-8", errors="replace"))
        total_abiertas += len(abiertas)
        total_completadas += len(completadas)
        for t in abiertas:
            dias = _antiguedad_dias(str(t["fecha"]), hoy)
            if dias is None:
                sin_fecha.append({"fichero": fp, "texto": t["texto"]})
            elif dias > max_dias:
                envejecidas.append({
                    "fichero": fp,
                    "fecha": t["fecha"],
                    "dias": dias,
                    "texto": t["texto"],
                })

    return {
        "abiertas": total_abiertas,
        "completadas": total_completadas,
        "envejecidas": envejecidas,
        "sin_fecha": sin_fecha,
    }


def _resolver_todo_path(args: argparse.Namespace, raiz: Path) -> Path:
    if args.file:
        p = Path(args.file)
        return p if p.is_absolute() else (raiz / p)
    if args.vault:
        return raiz / args.vault / "TODO.md"
    return raiz / "TODO.md"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Gestión de TODO.md con control de caducidad >120 días.")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz (útil para tests)")
    ap.add_argument("--file", default="", help="ruta a un TODO.md concreto")
    ap.add_argument("--vault", default="", help="operar sobre <vault>/TODO.md")
    ap.add_argument("--add", default="", help="añadir una tarea abierta con fecha de hoy")
    ap.add_argument("--ambito", default="", help="etiqueta opcional (#ambito) para --add")
    ap.add_argument("--done", default="", help="completar tarea (índice 1-based o subcadena)")
    ap.add_argument("--check", action="store_true", help="comprobar tareas envejecidas (>120 días)")
    ap.add_argument("--dias", type=int, default=120, help="umbral de caducidad en días (default 120)")
    ap.add_argument("--list", action="store_true", help="listar tareas abiertas")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ

    if args.add:
        tp = _resolver_todo_path(args, raiz)
        if not tp.is_file():
            print(f"ERROR: no existe {tp}")
            return 1
        linea = agregar_tarea(tp, args.add, ambito=args.ambito)
        print(f"OK: añadida en {tp.name}: {linea}")
        return 0

    if args.done:
        tp = _resolver_todo_path(args, raiz)
        if not tp.is_file():
            print(f"ERROR: no existe {tp}")
            return 1
        hecha = completar_tarea(tp, args.done)
        if not hecha:
            print(f"ERROR: no se encontró tarea abierta coincidente con '{args.done}'")
            return 1
        print(f"OK: completada en {tp.name}: {hecha}")
        return 0

    if args.list:
        tp = _resolver_todo_path(args, raiz)
        if not tp.is_file():
            print(f"ERROR: no existe {tp}")
            return 1
        abiertas, _ = _parsear_tareas(tp.read_text(encoding="utf-8", errors="replace"))
        hoy = date.today()
        print(f"TODO ({tp.name}): {len(abiertas)} abiertas")
        for idx, t in enumerate(abiertas, 1):
            dias = _antiguedad_dias(str(t["fecha"]), hoy)
            edad = f"{dias}d" if dias is not None else "sin fecha"
            print(f"  {idx}. [{t['fecha'] or '----'}] ({edad}) {t['texto']}")
        return 0

    # Por defecto o con --check
    if args.file or args.vault:
        rutas = [_resolver_todo_path(args, raiz)]
    else:
        rutas = [raiz / "TODO.md"] + [v / "TODO.md" for v in vaults_de_la_raiz(raiz)]

    res = revisar_ficheros(rutas, max_dias=args.dias)
    envejecidas: list[dict[str, object]] = res["envejecidas"]  # type: ignore[assignment]
    sin_fecha: list[dict[str, object]] = res["sin_fecha"]  # type: ignore[assignment]

    print(
        f"TODO CHECK: {res['abiertas']} abiertas · {res['completadas']} completadas · "
        f"{len(envejecidas)} envejecidas (>{args.dias}d) · {len(sin_fecha)} sin fecha"
    )
    for item in envejecidas:
        fp = Path(item["fichero"])  # type: ignore[arg-type]
        rel = fp.relative_to(raiz).as_posix() if fp.is_relative_to(raiz) else str(fp)
        print(f"  ⚠️  [{item['dias']}d] {rel}: {item['texto']}")
    for item in sin_fecha:
        fp = Path(item["fichero"])  # type: ignore[arg-type]
        rel = fp.relative_to(raiz).as_posix() if fp.is_relative_to(raiz) else str(fp)
        print(f"  ℹ️  [sin fecha] {rel}: {item['texto']}")

    return 1 if envejecidas else 0


if __name__ == "__main__":
    sys.exit(main())
