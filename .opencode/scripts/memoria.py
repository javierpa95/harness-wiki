#!/usr/bin/env python3
"""
memoria.py — Consulta y rotación de memory.md (Decisiones vigentes + Registro append-only).

Subcomandos:
    resumen   Muestra Decisiones vigentes y conteo por tipo en Registro.
    cola      Muestra las últimas N entradas de Registro (opcionalmente filtradas por tipo).
    rotar     Archiva entradas antiguas de Registro en una carpeta configurable preservando
              Decisiones vigentes y las últimas N entradas recientes.

Solo stdlib.
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _esquema import RAIZ  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TIPOS_VALIDOS = ("decision", "acuerdo", "harness", "aprendizaje", "pendiente", "resuelto")
RE_ENTRADA = re.compile(r"^- \[(\d{4}-\d{2}-\d{2})\]\s+([a-z]+)\s*\|\s*(.+)$")


def parsear_memoria(texto: str) -> dict[str, object]:
    """Divide memory.md en cabecera, vigentes y registro."""
    norm = texto.replace("\r\n", "\n")
    m_vig = re.search(r"^##\s+Decisiones vigentes\s*$", norm, re.M)
    m_reg = re.search(r"^##\s+Registro\s*$", norm, re.M)
    if not m_vig or not m_reg or m_reg.start() < m_vig.end():
        raise ValueError("memory.md debe contener '## Decisiones vigentes' seguido de '## Registro'")

    prefijo = norm[: m_vig.end()]
    bloque_vig = norm[m_vig.end() : m_reg.start()]
    bloque_reg = norm[m_reg.end() :]

    vigentes: list[str] = []
    for linea in bloque_vig.splitlines():
        s = linea.strip()
        if s.startswith("- "):
            vigentes.append(s)

    entradas: list[dict[str, str]] = []
    otras_reg: list[str] = []
    for linea in bloque_reg.splitlines():
        m = RE_ENTRADA.match(linea.strip())
        if m:
            entradas.append({
                "fecha": m.group(1),
                "tipo": m.group(2),
                "resumen": m.group(3).strip(),
                "raw": linea.strip(),
            })
        else:
            otras_reg.append(linea)

    return {
        "prefijo": prefijo,
        "bloque_vig": bloque_vig,
        "bloque_reg": bloque_reg,
        "vigentes": vigentes,
        "entradas": entradas,
        "otras_reg": otras_reg,
    }


def cmd_resumen(mem_path: Path) -> int:
    data = parsear_memoria(mem_path.read_text(encoding="utf-8"))
    vigentes: list[str] = data["vigentes"]  # type: ignore[assignment]
    entradas: list[dict[str, str]] = data["entradas"]  # type: ignore[assignment]

    print(f"MEMORIA: {mem_path.name}")
    print(f"Decisiones vigentes ({len(vigentes)}):")
    if vigentes:
        for v in vigentes:
            print(f"  {v}")
    else:
        print("  (ninguna todavía)")

    conteo = Counter(e["tipo"] for e in entradas)
    ultima = entradas[-1]["fecha"] if entradas else "—"
    print(f"\nRegistro append-only: {len(entradas)} entradas (última: {ultima})")
    if conteo:
        partes = [f"{k}={conteo[k]}" for k in TIPOS_VALIDOS if conteo[k]]
        extras = [f"{k}={v}" for k, v in conteo.items() if k not in TIPOS_VALIDOS]
        print("  Por tipo: " + ", ".join(partes + extras))
    return 0


def cmd_cola(mem_path: Path, n: int, tipo: str) -> int:
    data = parsear_memoria(mem_path.read_text(encoding="utf-8"))
    entradas: list[dict[str, str]] = data["entradas"]  # type: ignore[assignment]
    if tipo:
        entradas = [e for e in entradas if e["tipo"] == tipo]
    recientes = entradas[-n:] if n > 0 else []
    if not recientes:
        print("Sin entradas que mostrar.")
        return 0
    for e in recientes:
        print(e["raw"])
    return 0


def cmd_rotar(
    mem_path: Path,
    mantener: int,
    archivo_dir: Path,
    dry_run: bool,
) -> int:
    texto = mem_path.read_text(encoding="utf-8")
    data = parsear_memoria(texto)
    entradas: list[dict[str, str]] = data["entradas"]  # type: ignore[assignment]

    if len(entradas) <= mantener:
        print(
            f"SIN ROTACION: solo hay {len(entradas)} entradas "
            f"(umbral de retención: {mantener})."
        )
        return 0

    a_archivar = entradas[:-mantener] if mantener > 0 else entradas
    conservar = entradas[-mantener:] if mantener > 0 else []

    hoy = str(date.today())
    nombre_archivo = f"memory-archivo-{hoy[:7]}.md"
    destino = archivo_dir / nombre_archivo
    try:
        destino_rel = destino.resolve().relative_to(mem_path.resolve().parent).as_posix()
    except ValueError:
        destino_rel = destino.as_posix()

    if dry_run:
        print(
            f"[DRY-RUN] Rotaría {len(a_archivar)} entradas a {destino_rel} "
            f"(conservaría {len(conservar)} + 1 línea de registro de rotación)."
        )
        return 0

    archivo_dir.mkdir(parents=True, exist_ok=True)
    cabecera_archivo = (
        f"---\nupdated: {hoy}\ntags: [meta, memoria, archivo]\n---\n"
        f"# Archivo de memoria ({hoy[:7]})\n\n"
    )
    bloque_nuevo = "\n".join(e["raw"] for e in a_archivar) + "\n"
    if destino.is_file():
        existente = destino.read_text(encoding="utf-8").rstrip("\n")
        destino.write_text(existente + "\n" + bloque_nuevo, encoding="utf-8")
    else:
        destino.write_text(cabecera_archivo + bloque_nuevo, encoding="utf-8")

    # Reconstruir memory.md manteniendo intactos prefijo + bloque_vig + comentarios del Registro
    comentarios_reg = [
        l for l in data["otras_reg"]  # type: ignore[index]
        if l.strip().startswith("<!--") or l.strip().endswith("-->") or l.strip().startswith("Formato:")
        or l.strip().startswith("Tipos cerrados:") or l.strip().startswith("Rotación")
    ]
    nota_rotacion = (
        f"- [{hoy}] harness | Rotadas {len(a_archivar)} entradas antiguas a `{destino_rel}`."
    )
    lineas_reg = [""]
    if comentarios_reg:
        lineas_reg.extend(comentarios_reg)
        lineas_reg.append("")
    lineas_reg.extend(e["raw"] for e in conservar)
    lineas_reg.append(nota_rotacion)

    nuevo_texto = (
        str(data["prefijo"])
        + str(data["bloque_vig"])
        + "## Registro\n"
        + "\n".join(lineas_reg).rstrip("\n")
        + "\n"
    )
    mem_path.write_text(nuevo_texto, encoding="utf-8")
    print(f"OK: rotadas {len(a_archivar)} entradas -> {destino_rel} (conservadas: {len(conservar) + 1})")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Utilidad determinista para memory.md.")
    ap.add_argument("--file", default="", help="ruta a memory.md (por defecto raíz/memory.md)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("resumen", help="mostrar vigentes y resumen del registro")

    p_cola = sub.add_parser("cola", help="mostrar las últimas entradas del registro")
    p_cola.add_argument("-n", type=int, default=15, help="número de entradas recientes")
    p_cola.add_argument("--tipo", default="", choices=("",) + TIPOS_VALIDOS, help="filtrar por tipo")

    p_rot = sub.add_parser("rotar", help="archivar entradas antiguas del registro")
    p_rot.add_argument("--mantener", type=int, default=25, help="entradas recientes a conservar")
    p_rot.add_argument(
        "--archivo",
        default="_archivo/memoria",
        help="carpeta de archivo (relativa a la raíz o absoluta)",
    )
    p_rot.add_argument("--dry-run", action="store_true", help="simular sin escribir")

    args = ap.parse_args(argv)
    mem_path = Path(args.file).resolve() if args.file else (RAIZ / "memory.md")
    if not mem_path.is_file():
        print(f"ERROR: no existe {mem_path}")
        return 1

    try:
        if args.cmd == "resumen":
            return cmd_resumen(mem_path)
        if args.cmd == "cola":
            return cmd_cola(mem_path, args.n, args.tipo)
        if args.cmd == "rotar":
            arch = Path(args.archivo)
            if not arch.is_absolute():
                arch = mem_path.parent / arch
            return cmd_rotar(mem_path, args.mantener, arch, args.dry_run)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
