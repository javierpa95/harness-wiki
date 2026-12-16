#!/usr/bin/env python3
"""
vaultgraph.py — Servidor MCP local ligero (JSON-RPC 2.0 sobre stdio, solo stdlib).

Expone exactamente 6 verbos locales:
    estado   Resumen del sistema (vaults, foco activo, vigentes, TODO).
    huecos   Notas huérfanas, sin enlaces salientes y enlaces rotos.
    impacto  Entrantes y salientes de una nota antes de moverla o renombrarla.
    deuda    Tareas abiertas, vencidas (>120d) e ítems pendientes en CAPTURA.md.
    esquema  Config v3.0 (tipos/valores cerrados) y estado actual de check_schema.py.
    buscar   Búsqueda FTS5 local sobre notas.

Modo CLI de prueba rápida (--param evita problemas de comillado en PowerShell):
    python .opencode/mcp/vaultgraph.py --call estado
    python .opencode/mcp/vaultgraph.py --call buscar --param query=wikilinks
    python .opencode/mcp/vaultgraph.py --call buscar --args '{"query":"wikilinks"}'
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parent.parent.parent
SCRIPTS_DIR = RAIZ / ".opencode" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from _esquema import cargar_config, perfil_de_vault, vaults_de_la_raiz  # noqa: E402
import buscar as mod_buscar  # noqa: E402
import check_schema  # noqa: E402
import find_broken  # noqa: E402
import memoria  # noqa: E402
import todo  # noqa: E402

SERVER_INFO = {"name": "vaultgraph", "version": "2.0.0"}

TOOLS_SCHEMA = [
    {
        "name": "estado",
        "description": "Resumen rápido del estado del repositorio (vaults, foco activo, vigentes, tareas).",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "huecos",
        "description": "Detecta notas huérfanas, notas sin salientes y enlaces rotos por vault.",
        "inputSchema": {
            "type": "object",
            "properties": {"vault": {"type": "string", "description": "Vault opcional a filtrar"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "impacto",
        "description": "Muestra qué notas enlazan a una nota y cuáles enlaza (antes de mover/renombrar).",
        "inputSchema": {
            "type": "object",
            "properties": {"nota": {"type": "string", "description": "Nombre o ruta de la nota"}},
            "required": ["nota"],
            "additionalProperties": False,
        },
    },
    {
        "name": "deuda",
        "description": "Inventario de TODO.md (raíz y vaults), tareas >120 días y bandeja de CAPTURA.md.",
        "inputSchema": {
            "type": "object",
            "properties": {"dias": {"type": "integer", "default": 120}},
            "additionalProperties": False,
        },
    },
    {
        "name": "esquema",
        "description": "Resumen de config.json v3.0 y validación actual de esquema por vault.",
        "inputSchema": {
            "type": "object",
            "properties": {"vault": {"type": "string", "description": "Vault opcional"}},
            "additionalProperties": False,
        },
    },
    {
        "name": "buscar",
        "description": "Búsqueda local FTS5 sobre todas las notas del repositorio.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Texto a buscar"},
                "vault": {"type": "string", "description": "Vault opcional"},
                "tipo": {"type": "string", "description": "Tipo de nota opcional"},
                "limit": {"type": "integer", "default": 10},
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
]


def tool_estado(raiz: Path = RAIZ) -> dict[str, Any]:
    vaults = [v.name for v in vaults_de_la_raiz(raiz)]
    vigentes = 0
    entradas = 0
    mem_path = raiz / "memory.md"
    if mem_path.is_file():
        try:
            m = memoria.parsear_memoria(mem_path.read_text(encoding="utf-8"))
            vigentes = len(m["vigentes"])  # type: ignore[arg-type]
            entradas = len(m["entradas"])  # type: ignore[arg-type]
        except ValueError:
            pass

    rutas_todo = [raiz / "TODO.md"] + [raiz / v / "TODO.md" for v in vaults]
    res_todo = todo.revisar_ficheros(rutas_todo, max_dias=120)

    casillas_ocupadas = 0
    ctx = raiz / "CONTEXTO_ACTIVO.md"
    if ctx.is_file():
        for m_obj in re.finditer(r"^- \*\*Objetivo:\*\*\s*(.+)$", ctx.read_text(encoding="utf-8"), re.M):
            val = m_obj.group(1).strip()
            if val and not val.startswith("*(vacío"):
                casillas_ocupadas += 1

    return {
        "vaults": vaults,
        "foco_casillas_activas": casillas_ocupadas,
        "memoria_vigentes": vigentes,
        "memoria_entradas": entradas,
        "todo_abiertas": res_todo["abiertas"],
        "todo_envejecidas_120d": len(res_todo["envejecidas"]),  # type: ignore[arg-type]
    }


def tool_huecos(args: dict[str, Any], raiz: Path = RAIZ) -> dict[str, Any]:
    vault = str(args.get("vault", "") or "")
    grafo = mod_buscar.analizar_huecos(raiz=raiz, vault=vault)
    vaults = [raiz / vault] if vault else vaults_de_la_raiz(raiz)
    rotos: dict[str, Any] = {}
    for v in vaults:
        if v.is_dir():
            r = find_broken.escanear_vault(v, validar_anclas=True)
            if r["total_rotos"]:
                rotos[v.name] = r["rotos"]
    return {
        "notas_contenido": grafo["notas_contenido"],
        "huerfanas": grafo["huerfanas"],
        "sin_salientes": grafo["sin_salientes"],
        "enlaces_rotos": rotos,
    }


def tool_impacto(args: dict[str, Any], raiz: Path = RAIZ) -> dict[str, Any]:
    nota = str(args.get("nota", "")).strip()
    if not nota:
        return {"error": "Se requiere el parámetro 'nota'"}
    return mod_buscar.grafo_nota(nota, raiz=raiz)


def tool_deuda(args: dict[str, Any], raiz: Path = RAIZ) -> dict[str, Any]:
    dias = int(args.get("dias", 120))
    vaults = vaults_de_la_raiz(raiz)
    rutas = [raiz / "TODO.md"] + [v / "TODO.md" for v in vaults]
    res = todo.revisar_ficheros(rutas, max_dias=dias)

    captura_pendientes = []
    cap_path = raiz / "CAPTURA.md"
    if cap_path.is_file():
        for linea in cap_path.read_text(encoding="utf-8", errors="replace").splitlines():
            s = linea.strip()
            if s.startswith("- [ ]"):
                captura_pendientes.append(s)

    return {
        "umbral_dias": dias,
        "todo_abiertas": res["abiertas"],
        "todo_completadas": res["completadas"],
        "todo_envejecidas": [
            {
                "fichero": Path(x["fichero"]).relative_to(raiz).as_posix()
                if Path(x["fichero"]).is_relative_to(raiz)
                else str(x["fichero"]),
                "dias": x["dias"],
                "texto": x["texto"],
            }
            for x in res["envejecidas"]  # type: ignore[union-attr]
        ],
        "captura_pendientes": captura_pendientes,
    }


def tool_esquema(args: dict[str, Any], raiz: Path = RAIZ) -> dict[str, Any]:
    cfg = cargar_config(raiz)
    vault = str(args.get("vault", "") or "")
    vaults = [raiz / vault] if vault else vaults_de_la_raiz(raiz)
    perfil = perfil_de_vault(cfg, vault or None)
    informes = [check_schema.escanear_vault(v, cfg) for v in vaults if v.is_dir()]
    return {
        "version": cfg.get("version"),
        "perfil": perfil["nombre"],
        "tipos": perfil["tipos"],
        "estados": perfil["estados"],
        "valores_cerrados": perfil["valores_cerrados"],
        "validacion": [
            {
                "vault": inf["meta"]["vault"],
                "notas": inf["meta"]["notas_escaneadas"],
                "errores": inf["meta"]["errores"],
                "resumen": inf["resumen"],
            }
            for inf in informes
        ],
    }


def tool_buscar(args: dict[str, Any], raiz: Path = RAIZ) -> dict[str, Any]:
    query = str(args.get("query", "")).strip()
    if not query:
        return {"error": "Se requiere el parámetro 'query'"}
    hits = mod_buscar.buscar_fts(
        query,
        raiz=raiz,
        vault=str(args.get("vault", "") or ""),
        tipo=str(args.get("tipo", "") or ""),
        limit=int(args.get("limit", 10)),
    )
    return {"query": query, "total": len(hits), "resultados": hits}


def ejecutar_verbo(nombre: str, argumentos: dict[str, Any] | None = None, raiz: Path = RAIZ) -> dict[str, Any]:
    args = argumentos or {}
    if nombre == "estado":
        return tool_estado(raiz)
    if nombre == "huecos":
        return tool_huecos(args, raiz)
    if nombre == "impacto":
        return tool_impacto(args, raiz)
    if nombre == "deuda":
        return tool_deuda(args, raiz)
    if nombre == "esquema":
        return tool_esquema(args, raiz)
    if nombre == "buscar":
        return tool_buscar(args, raiz)
    raise ValueError(f"Verbo desconocido: {nombre}")


def manejar_mensaje(msg: dict[str, Any], raiz: Path = RAIZ) -> dict[str, Any] | None:
    """Procesa un mensaje JSON-RPC 2.0 MCP y devuelve respuesta (o None si es notificación)."""
    method = msg.get("method", "")
    msg_id = msg.get("id")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": msg_id,
            "result": {
                "protocolVersion": params.get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS_SCHEMA}}
    if method == "tools/call":
        name = params.get("name", "")
        arguments = params.get("arguments") or {}
        try:
            payload = ejecutar_verbo(name, arguments, raiz=raiz)
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "content": [
                        {"type": "text", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
                    ]
                },
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": f"Error en '{name}': {exc}"}],
                },
            }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": msg_id, "result": {}}

    if msg_id is None:
        return None
    return {
        "jsonrpc": "2.0",
        "id": msg_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def bucle_stdio(raiz: Path = RAIZ) -> int:
    for linea in sys.stdin:
        s = linea.strip()
        if not s:
            continue
        try:
            msg = json.loads(s)
        except json.JSONDecodeError:
            continue
        resp = manejar_mensaje(msg, raiz=raiz)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Servidor MCP local vaultgraph (6 verbos).",
        epilog=(
            "Ejemplos: --call estado | --call buscar --param query=wikilinks | "
            "--call deuda --param dias=30 (--param admite clave=valor repetible y "
            "funciona igual en PowerShell, CMD y bash)."
        ),
    )
    ap.add_argument("--call", default="", help="invocar un verbo directamente por CLI")
    ap.add_argument("--args", default="{}", help="argumentos JSON para --call")
    ap.add_argument(
        "--param",
        action="append",
        default=[],
        metavar="CLAVE=VALOR",
        help="argumento clave=valor para --call (repetible; se fusiona con --args)",
    )
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    if args.call:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        try:
            entrada = json.loads(args.args)
        except json.JSONDecodeError as exc:
            ap.error(f"--args no es JSON válido: {exc}")
        if not isinstance(entrada, dict):
            ap.error("--args debe ser un objeto JSON (p. ej. '{\"query\":\"wikilinks\"}')")
        for par in args.param:
            if "=" not in par:
                ap.error(f"--param debe tener forma clave=valor: {par!r}")
            clave, valor = par.split("=", 1)
            clave = clave.strip()
            if not clave:
                ap.error(f"--param sin clave: {par!r}")
            entrada[clave] = valor
        res = ejecutar_verbo(args.call, entrada, raiz=raiz)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0
    return bucle_stdio(raiz)


if __name__ == "__main__":
    sys.exit(main())
