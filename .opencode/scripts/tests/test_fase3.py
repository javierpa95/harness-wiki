#!/usr/bin/env python3
"""Tests unitarios para Fase 3: buscar.py, vaultgraph.py, sync_agentes.py, guard_pre_tool.py y cierre_sesion.py."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
RAIZ = SCRIPTS_DIR.parent.parent
MCP_DIR = RAIZ / ".opencode" / "mcp"
AGENTS_SCRIPTS_DIR = RAIZ / ".agents" / "scripts"

for p in (SCRIPTS_DIR, MCP_DIR, AGENTS_SCRIPTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import buscar  # noqa: E402
import cierre_sesion  # noqa: E402
import guard_pre_tool  # noqa: E402
import sync_agentes  # noqa: E402
import vaultgraph  # noqa: E402


class TestFase3(unittest.TestCase):
    def test_buscar_fts_y_grafo_sobre_repo(self) -> None:
        hits = buscar.buscar_fts("wikilinks", raiz=RAIZ, vault="ejemplo", forzar_reindex=True)
        self.assertTrue(hits)
        self.assertTrue(any("una-nota-de-muestra.md" in h["ruta"] for h in hits))

        g = buscar.grafo_nota("una-nota-de-muestra", raiz=RAIZ)
        self.assertTrue(g["encontrada"])
        self.assertIn("index", g["salientes"])

    def test_buscar_normaliza_tildes_y_aliases_escapados_en_tablas(self) -> None:
        # Consulta sin tilde debe encontrar el término acentuado ("sección")
        hits = buscar.buscar_fts("seccion", raiz=RAIZ, vault="ejemplo", forzar_reindex=True)
        self.assertTrue(any("una-nota-de-muestra.md" in h["ruta"] for h in hits))
        # Un wikilink escapado en tabla (`[[nota\|alias]]`) cuenta como enlace entrante
        g = buscar.grafo_nota("una-nota-de-muestra", raiz=RAIZ)
        self.assertTrue(g["encontrada"])
        self.assertIn("ejemplo/index.md", g["entrantes"])

    def test_vaultgraph_cli_param(self) -> None:
        import contextlib
        import io

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vaultgraph.main(
                ["--call", "buscar", "--param", "query=wikilinks", "--raiz", str(RAIZ)]
            )
        self.assertEqual(rc, 0)
        data = json.loads(buf.getvalue())
        self.assertEqual(data["query"], "wikilinks")
        self.assertTrue(data["resultados"])

    def test_vaultgraph_6_verbos_y_jsonrpc(self) -> None:
        resp_init = vaultgraph.manejar_mensaje(
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}, raiz=RAIZ
        )
        self.assertEqual(resp_init["result"]["serverInfo"]["name"], "vaultgraph")

        resp_list = vaultgraph.manejar_mensaje(
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, raiz=RAIZ
        )
        nombres = [t["name"] for t in resp_list["result"]["tools"]]
        self.assertEqual(nombres, ["estado", "huecos", "impacto", "deuda", "esquema", "buscar"])

        for verbo, args in (
            ("estado", {}),
            ("huecos", {"vault": "ejemplo"}),
            ("impacto", {"nota": "una-nota-de-muestra"}),
            ("deuda", {}),
            ("esquema", {"vault": "ejemplo"}),
            ("buscar", {"query": "esquema"}),
        ):
            r = vaultgraph.manejar_mensaje(
                {
                    "jsonrpc": "2.0",
                    "id": 10,
                    "method": "tools/call",
                    "params": {"name": verbo, "arguments": args},
                },
                raiz=RAIZ,
            )
            self.assertNotIn("isError", r["result"], f"Verbo {verbo} dio error: {r}")
            parsed = json.loads(r["result"]["content"][0]["text"])
            self.assertIsInstance(parsed, dict)

    def test_sync_agentes_propaga_y_detecta_deriva(self) -> None:
        # El repo real debe estar sincronizado (todos model: null)
        self.assertEqual(sync_agentes.main(["--check", "--raiz", str(RAIZ)]), 0)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".opencode" / "agents").mkdir(parents=True)
            (root / "agentes.json").write_text(
                json.dumps(
                    {
                        "roles": {"orquestador": {"model": "demo/modelo-pro"}},
                        "mapeo_agentes": {"obsidian": "orquestador"},
                    }
                ),
                encoding="utf-8",
            )
            agent_file = root / ".opencode" / "agents" / "obsidian.md"
            agent_file.write_text("---\nmode: primary\n---\n# obsidian\n", encoding="utf-8")

            # Hay deriva antes de sincronizar
            self.assertEqual(sync_agentes.main(["--check", "--raiz", str(root)]), 1)
            # Sincronizar aplica model: demo/modelo-pro
            self.assertEqual(sync_agentes.main(["--raiz", str(root)]), 0)
            self.assertIn("model: demo/modelo-pro", agent_file.read_text(encoding="utf-8"))
            # Ya está sincronizado
            self.assertEqual(sync_agentes.main(["--check", "--raiz", str(root)]), 0)

    def test_guard_pre_tool_reglas_criticas(self) -> None:
        # 1. Bloquear secretos y carpetas protegidas
        for path in (".env", "sub/.env.local", "_claves/api.txt", "credentials/api.json", "_private/nota.md", "_local/x.md", "_no-sync/x.md"):
            res = guard_pre_tool.evaluar_evento(
                {"tool": "write_to_file", "input": {"TargetFile": path, "CodeContent": "x"}},
                raiz=RAIZ,
            )
            self.assertEqual(res["decision"], "deny", f"Debía bloquear {path}")

        # 2. Bloquear escritura por shell
        for cmd in ("echo hola > nota.md", "Set-Content foo.md bar", "Get-Content a | Out-File b.md"):
            res = guard_pre_tool.evaluar_evento(
                {"tool": "run_command", "input": {"CommandLine": cmd}}, raiz=RAIZ
            )
            self.assertEqual(res["decision"], "deny", f"Debía bloquear shell write: {cmd}")

        # 3. Bloquear git init dentro de vault y git push --force
        r_init = guard_pre_tool.evaluar_evento(
            {"tool": "run_command", "input": {"CommandLine": "git init", "Cwd": str(RAIZ / "ejemplo")}},
            raiz=RAIZ,
        )
        self.assertEqual(r_init["decision"], "deny")

        r_force = guard_pre_tool.evaluar_evento(
            {"tool": "run_command", "input": {"CommandLine": "git push --force origin main"}},
            raiz=RAIZ,
        )
        self.assertEqual(r_force["decision"], "deny")

        # 3-bis. Formato {toolCall: {name, args}} (el que envía el plugin obsidian-guard)
        r_tc = guard_pre_tool.evaluar_evento(
            {
                "toolCall": {
                    "name": "bash",
                    "args": {"command": "echo hola > nota.md"},
                }
            },
            raiz=RAIZ,
        )
        self.assertEqual(r_tc["decision"], "deny")

        # 4. Pedir ask en destructivos rm / del / Remove-Item
        for cmd in ("rm archivo.md", "del archivo.md", "Remove-Item archivo.md"):
            res = guard_pre_tool.evaluar_evento(
                {"tool": "run_command", "input": {"CommandLine": cmd}}, raiz=RAIZ
            )
            self.assertEqual(res["decision"], "ask", f"Debía pedir ask en: {cmd}")

        # 5. Validar YAML v3.0 al escribir nota dentro de un vault
        nota_mala = "---\ntype: note\nestado: permanente\n---\n# Mala\n"
        r_yaml_bad = guard_pre_tool.evaluar_evento(
            {
                "tool": "write_to_file",
                "input": {
                    "TargetFile": str(RAIZ / "ejemplo" / "nueva.md"),
                    "CodeContent": nota_mala,
                },
            },
            raiz=RAIZ,
        )
        self.assertEqual(r_yaml_bad["decision"], "deny")

        nota_buena = "---\ntitle: Buena\ntipo: zettel\ncreated: 2026-12-14\nmadurez: semilla\n---\n# Buena\n"
        r_yaml_ok = guard_pre_tool.evaluar_evento(
            {
                "tool": "write_to_file",
                "input": {
                    "TargetFile": str(RAIZ / "ejemplo" / "nueva.md"),
                    "CodeContent": nota_buena,
                },
            },
            raiz=RAIZ,
        )
        self.assertEqual(r_yaml_ok["decision"], "allow")

    def test_cierre_sesion_funciona_con_y_sin_git(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            info_sin_git = cierre_sesion.analizar_git(base)
            self.assertFalse(info_sin_git["en_repo"])
            if not info_sin_git["git_disponible"]:
                self.skipTest("git no está instalado en esta máquina")
            repo = base / "repo"
            repo.mkdir()
            subprocess.run(
                ["git", "init", "-q", str(repo)], check=True, capture_output=True
            )
            info_con_git = cierre_sesion.analizar_git(repo)
            self.assertTrue(info_con_git["en_repo"])


if __name__ == "__main__":
    unittest.main()
