#!/usr/bin/env python3
"""
check_schema.py — Validador determinista del frontmatter contra config.json.

Los VALORES válidos no viven aquí: se LEEN de `config.json` (raíz), la fuente legible por
máquina. Genera un informe accionable (problemas agrupados + censo + sugerencias de config).

Un "vault" es toda carpeta de primer nivel que contiene `AGENTS.md`.
Uso:
    python .opencode/scripts/check_schema.py                # todos los vaults
    python .opencode/scripts/check_schema.py --vault ejemplo # un vault
    python .opencode/scripts/check_schema.py --out informe.json
Solo stdlib (sin PyYAML): parsea frontmatter simple (clave: valor y listas "- ").
"""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent.parent  # .opencode/scripts/ -> raíz
SKIP_DIRS = {".obsidian", ".git", ".trash", ".opencode", ".stfolder", ".stversions",
             "node_modules", "__pycache__", "_local", "_no-sync"}
# Infra del vault: por nombre, en cualquier carpeta — sin YAML de contenido por diseño
INFRA_NAMES = {"AGENTS.md", "README.md", "index.md", "log.md", "memory.md",
               "relaciones.md", "SISTEMA.md"}
MAX_ITEMS = 50  # por problema en el informe (el LLM itera; nunca volcar miles)


def parse_frontmatter(texto):
    """Devuelve (dict|None, error|None). Parser simple: clave: valor y listas '- '."""
    if not texto.startswith("---"):
        return None, "sin frontmatter"
    fin = texto.find("\n---", 3)
    if fin == -1:
        return None, "frontmatter incompleto"
    datos, clave = {}, None
    for linea in texto[3:fin].splitlines():
        if not linea.strip() or linea.strip().startswith("#"):
            continue
        m = re.match(r"^\s*- ?(.*)$", linea)
        if m and clave and isinstance(datos.get(clave), list):
            datos[clave].append(m.group(1).strip().strip('"'))
            continue
        if linea.startswith((" ", "\t")):
            continue  # bloque anidado: no interesa, ignorar
        m2 = re.match(r"^([\w ÁÉÍÓÚáéíóúÑñü]+?):\s*(.*)$", linea)
        if m2:
            clave, val = m2.group(1).strip(), m2.group(2).strip().strip('"')
            datos[clave] = val if val else []
    return datos, None


def escanear_vault(vault: Path, cfg):
    n = cfg["notas"]
    tipos_ok = set(n["tipos"])
    estados_ok = set(n.get("estados", []))
    obligatorios = [c for c in n.get("campos_obligatorios", []) if c != "tipo"]

    p = {k: [] for k in ("sin_frontmatter", "yaml_roto", "sin_tipo", "sin_campo",
                         "tipo_invalido", "estado_invalido")}
    huerfanos = {"tipo": Counter(), "estado": Counter()}
    ejemplos = {"tipo": {}, "estado": {}}
    censos = {"tipo": Counter(), "estado": Counter()}
    total = 0

    for raiz_dir, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith(".")]
        for f in files:
            if not f.endswith(".md"):
                continue
            fp = Path(raiz_dir) / f
            rel = fp.relative_to(vault).as_posix()
            es_infra = f in INFRA_NAMES
            try:
                texto = fp.read_text(encoding="utf-8", errors="replace")
            except OSError as e:
                p["yaml_roto"].append({"f": rel, "d": f"lectura: {e}"})
                continue
            total += 1
            datos, err = parse_frontmatter(texto)
            if datos is None:
                if es_infra:
                    continue
                p["sin_frontmatter" if err == "sin frontmatter" else "yaml_roto"].append(
                    {"f": rel, "d": err})
                continue
            if es_infra:
                continue

            tipo = datos.get("tipo")
            if isinstance(tipo, list):
                tipo = tipo[0] if tipo else None
            if not tipo:
                p["sin_tipo"].append({"f": rel, "d": "sin tipo:"})
            elif tipo not in tipos_ok:
                p["tipo_invalido"].append({"f": rel, "d": f"tipo: {tipo}"})
                huerfanos["tipo"][str(tipo)] += 1
                ejemplos["tipo"].setdefault(str(tipo), rel)
            else:
                censos["tipo"][tipo] += 1

            estado = datos.get("estado")
            if isinstance(estado, list):
                estado = estado[0] if estado else None
            if estado:
                censos["estado"][str(estado)] += 1
                if estado not in estados_ok:
                    p["estado_invalido"].append({"f": rel, "d": f"estado: {estado}"})
                    huerfanos["estado"][str(estado)] += 1
                    ejemplos["estado"].setdefault(str(estado), rel)

            faltan = [c for c in obligatorios if not datos.get(c)]
            if faltan:
                p["sin_campo"].append({"f": rel, "d": ", ".join(faltan)})

    def cap(lista):
        return lista[:MAX_ITEMS] + ([f"…y {len(lista) - MAX_ITEMS} más"]
                                    if len(lista) > MAX_ITEMS else [])

    problemas = {k: cap(v) for k, v in p.items() if v}
    sugerencias = [
        {"campo": campo, "valor": valor, "n": cnt, "ejemplo": ejemplos[campo].get(valor)}
        for campo, c in huerfanos.items() for valor, cnt in c.most_common()
    ]
    return {"meta": {"vault": vault.name, "generado": str(date.today()),
                     "notas_escaneadas": total},
            "resumen": {k: len(v) for k, v in p.items() if v},
            "censo": {k: dict(c.most_common()) for k, c in censos.items() if c},
            "problemas": problemas,
            "sugerencias_config": sugerencias}


def vaults_de_la_raiz():
    return sorted(d for d in RAIZ.iterdir()
                  if d.is_dir() and not d.name.startswith(".")
                  and (d / "AGENTS.md").is_file())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default="", help="un vault concreto (carpeta con AGENTS.md)")
    ap.add_argument("--out", default="", help="informe JSON a fichero")
    args = ap.parse_args()

    cfg = json.loads((RAIZ / "config.json").read_text(encoding="utf-8"))
    vaults = [RAIZ / args.vault] if args.vault else vaults_de_la_raiz()
    if args.vault and not vaults[0].is_dir():
        print(f"NO EXISTE el vault: {vaults[0]}")
        return 1

    informes = [escanear_vault(v, cfg) for v in vaults]
    for inf in informes:
        linea = (f"ESQUEMA: {inf['meta']['vault']}  ·  {inf['meta']['notas_escaneadas']} notas"
                 f"  ·  config v{cfg.get('version')}")
        print(f"{linea}\nProblemas: {json.dumps(inf['resumen'], ensure_ascii=False)}")
        if inf["sugerencias_config"]:
            print("Sugerencias para config.json (valores en la calle que no están en config):")
            print("\n".join(f"  - {s['campo']}: '{s['valor']}' ×{s['n']}"
                            for s in inf["sugerencias_config"][:20]))

    if args.out:
        Path(args.out).write_text(json.dumps(informes, ensure_ascii=False, indent=2),
                                  encoding="utf-8")
        print(f"Informe JSON: {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
