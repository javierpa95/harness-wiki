#!/usr/bin/env python3
"""
guard_pre_tool.py — Guardián determinista PreToolUse genérico (multi-harness).

Lee un evento JSON por stdin (o vía --test-json) con forma flexible:
    {"tool": "run_command"|"bash"|"write_to_file"|"edit", "input": {...}}

Devuelve en stdout JSON:
    {"decision": "allow"|"ask"|"deny", "reason": "..."}
Exit code: 0 para allow/ask, 2 para deny.

Reglas duras (100% genéricas, sin rutas personales):
  - DENY acceso/escritura a .env*, _claves/, credentials/, _private/, _local/, _no-sync/, *.key, *.pem
  - DENY escritura de ficheros vía shell (>, >>, Set-Content, Out-File, WriteAllText, tee)
  - DENY `git init` dentro de vaults
  - DENY `git push --force` / `git push -f`
  - DENY notas Markdown dentro de un vault con YAML v3.0 inválido (vía _esquema.py)
  - ASK comandos destructivos (rm, del, Remove-Item, rmdir)

Solo stdlib.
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

from _esquema import (  # noqa: E402
    cargar_config,
    es_exenta,
    validar_texto,
    vaults_de_la_raiz,
)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

PROTECTED_SEGMENTS = {"_claves", "credentials", "_private", "_local", "_no-sync"}
PROTECTED_EXTS = (".key", ".pem")

RE_SHELL_WRITE = re.compile(
    r"(?:(^|[^0-9&])>>?\s*[^&\s]|Set-Content\b|Out-File\b|Add-Content\b|"
    r"WriteAllText\b|WriteAllLines\b|\btee\s+(?:-a\s+)?[^\s|]+)",
    re.I,
)
RE_FORCE_PUSH = re.compile(r"\bgit\s+push\b[^\n]*(?:--force(?:-with-lease)?|\s-f\b)", re.I)
RE_GIT_INIT = re.compile(r"\bgit\s+init\b", re.I)
RE_DESTRUCTIVE = re.compile(
    r"(?:^|[;&|]\s*)(?:rm|del|erase|rmdir|ri|Remove-Item)\b",
    re.I,
)


def _normalizar_ruta(ruta: str) -> str:
    return ruta.strip().replace("\\", "/")


def _es_ruta_protegida(ruta: str) -> str | None:
    norm = _normalizar_ruta(ruta)
    if not norm:
        return None
    partes = [p for p in norm.split("/") if p and p != "."]
    for parte in partes:
        low = parte.lower()
        if low == ".env" or low.startswith(".env."):
            return f"acceso bloqueado a fichero de secretos '{parte}'"
        if low in PROTECTED_SEGMENTS:
            return f"acceso bloqueado a carpeta protegida '{parte}/'"
    if partes:
        ultimo = partes[-1].lower()
        if ultimo.endswith(PROTECTED_EXTS):
            return f"acceso bloqueado a clave privada '{partes[-1]}'"
    return None


def _extraer_rutas_de_comando(cmd: str) -> list[str]:
    tokens = re.findall(r"""(?:"([^"]+)"|'([^']+)'|(\S+))""", cmd)
    return [a or b or c for a, b, c in tokens]


def _evaluar_shell(cmd: str, cwd: str, raiz: Path) -> dict[str, str]:
    if not cmd.strip():
        return {"decision": "allow", "reason": "comando vacío"}

    # 1. Rutas protegidas mencionadas en el comando
    for tok in _extraer_rutas_de_comando(cmd):
        motivo = _es_ruta_protegida(tok)
        if motivo:
            return {"decision": "deny", "reason": motivo}

    # 2. git push --force / -f
    if RE_FORCE_PUSH.search(cmd):
        return {
            "decision": "deny",
            "reason": "git push --force / -f está prohibido por contrato (AGENTS.md §3)",
        }

    # 3. git init dentro de un vault
    if RE_GIT_INIT.search(cmd):
        vault_names = {v.name.lower() for v in vaults_de_la_raiz(raiz)}
        cwd_norm = _normalizar_ruta(cwd).lower()
        if any(f"/{vn}" in cwd_norm or cwd_norm.endswith(vn) for vn in vault_names):
            return {
                "decision": "deny",
                "reason": "prohibido ejecutar 'git init' dentro de un vault (un solo repo en la raíz)",
            }
        for tok in _extraer_rutas_de_comando(cmd):
            t_norm = _normalizar_ruta(tok).lower().strip("/")
            if t_norm in vault_names or any(t_norm.startswith(f"{vn}/") for vn in vault_names):
                return {
                    "decision": "deny",
                    "reason": "prohibido ejecutar 'git init' sobre un vault individual",
                }

    # 4. Escritura de ficheros vía shell
    # Ignorar redirecciones inocuas a /dev/null o NUL o 2>&1
    cmd_sin_null = re.sub(r"2?>&1|>\s*(?:/dev/null|\$null|NUL)\b", "", cmd, flags=re.I)
    if RE_SHELL_WRITE.search(cmd_sin_null):
        return {
            "decision": "deny",
            "reason": "prohibido escribir ficheros vía shell (AGENTS.md §4); usa herramientas de edición del harness",
        }

    # 5. Comandos destructivos -> ask
    if RE_DESTRUCTIVE.search(cmd):
        return {
            "decision": "ask",
            "reason": "comando destructivo de borrado (rm/del/Remove-Item): requiere confirmación explícita",
        }

    return {"decision": "allow", "reason": "comando permitido"}


def _evaluar_fichero(
    ruta_str: str,
    contenido: str | None,
    es_escritura_completa: bool,
    raiz: Path,
) -> dict[str, str]:
    motivo = _es_ruta_protegida(ruta_str)
    if motivo:
        return {"decision": "deny", "reason": motivo}

    if not contenido or not es_escritura_completa:
        return {"decision": "allow", "reason": "fichero permitido"}

    fp = Path(ruta_str)
    if not fp.is_absolute():
        fp = (raiz / fp).resolve()
    if fp.suffix.lower() != ".md":
        return {"decision": "allow", "reason": "no es nota Markdown"}

    try:
        rel = fp.relative_to(raiz.resolve())
    except ValueError:
        return {"decision": "allow", "reason": "fuera de la raíz del repositorio"}

    if len(rel.parts) < 2:
        return {"decision": "allow", "reason": "fichero de raíz"}

    vault_name = rel.parts[0]
    vault_dir = raiz / vault_name
    if not (vault_dir / "AGENTS.md").is_file():
        return {"decision": "allow", "reason": "carpeta no es un vault"}

    if es_exenta(fp, vault_dir):
        return {"decision": "allow", "reason": "fichero de infraestructura exento"}

    cfg = cargar_config(raiz)
    res = validar_texto(contenido, cfg, vault_name=vault_name, es_nueva=False)
    if res["errores"]:
        detalles = "; ".join(f"[{e['codigo']}] {e['detalle']}" for e in res["errores"][:5])
        return {
            "decision": "deny",
            "reason": f"YAML v3.0 inválido en {rel.as_posix()}: {detalles}",
        }
    return {"decision": "allow", "reason": "YAML v3.0 válido"}


def evaluar_evento(evento: dict[str, Any], raiz: Path = RAIZ) -> dict[str, str]:
    # Formatos aceptados: {tool, input} / {tool_name, tool_input} / {toolCall: {name, args}}
    tc = evento.get("toolCall")
    if not isinstance(tc, dict):
        tc = {}
    tool = str(evento.get("tool") or evento.get("tool_name") or tc.get("name") or "").lower()
    inp = evento.get("input") or evento.get("tool_input") or tc.get("args") or {}
    if not isinstance(inp, dict):
        inp = {}

    if any(k in tool for k in ("bash", "shell", "command", "terminal")):
        cmd = str(inp.get("command") or inp.get("CommandLine") or inp.get("cmd") or "")
        cwd = str(inp.get("cwd") or inp.get("Cwd") or "")
        return _evaluar_shell(cmd, cwd, raiz)

    ruta = str(
        inp.get("file_path")
        or inp.get("path")
        or inp.get("TargetFile")
        or inp.get("AbsolutePath")
        or ""
    )
    contenido = inp.get("content") or inp.get("CodeContent")
    es_completa = contenido is not None and (
        "write" in tool or str(contenido).lstrip("\ufeff").startswith("---")
    )
    return _evaluar_fichero(
        ruta,
        str(contenido) if contenido is not None else None,
        es_escritura_completa=es_completa,
        raiz=raiz,
    )


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Hook PreToolUse determinista de Harness-Wiki.")
    ap.add_argument("--test-json", default="", help="evaluar un evento JSON inline (para pruebas)")
    ap.add_argument("--raiz", default="", help="ruta alternativa de raíz")
    args = ap.parse_args(argv)

    raiz = Path(args.raiz).resolve() if args.raiz else RAIZ
    raw = args.test_json if args.test_json else sys.stdin.read().strip()
    if not raw:
        res = {"decision": "allow", "reason": "sin entrada"}
    else:
        try:
            evento = json.loads(raw)
            res = evaluar_evento(evento, raiz=raiz)
        except json.JSONDecodeError as exc:
            res = {"decision": "allow", "reason": f"payload no JSON ignorado: {exc}"}

    print(json.dumps(res, ensure_ascii=False))
    return 2 if res["decision"] == "deny" else 0


if __name__ == "__main__":
    sys.exit(main())
