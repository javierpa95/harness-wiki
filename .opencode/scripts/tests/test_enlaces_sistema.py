#!/usr/bin/env python3
"""Tests unitarios para find_broken.py v2, check_agents.py y check_sistema.py."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import _esquema  # noqa: E402
import check_agents  # noqa: E402
import check_sistema  # noqa: E402
import find_broken  # noqa: E402


class TestEnlacesYSistema(unittest.TestCase):
    def test_find_broken_v2_adjuntos_anclas_y_rutas_windows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "estudio"
            (vault / "sub").mkdir(parents=True)
            (vault / "adjuntos").mkdir()
            (vault / "adjuntos" / "diagrama.png").write_bytes(b"PNG")
            (vault / "sub" / "objetivo.md").write_text(
                "# Objetivo\n\n## Sección Clave\nContenido.\n",
                encoding="utf-8",
            )
            (vault / "nota.md").write_text(
                "# Nota\n\n"
                "- [[sub\\objetivo#Sección Clave|ver]]\n"
                "- ![[diagrama.png]]\n"
                "- [md ok](sub/objetivo.md#seccion-clave)\n"
                "- [externo](https://example.com)\n"
                "- `[[ignorado-en-codigo]]`\n"
                "- [[sub/objetivo#Ancla Inexistente]]\n"
                "- [[nota-fantasma]]\n",
                encoding="utf-8",
            )

            res = find_broken.escanear_vault(vault, validar_anclas=True)
            self.assertEqual(res["total_rotos"], 2)
            rotos_nota = res["rotos"]["nota.md"]
            self.assertTrue(any("Ancla Inexistente" in r for r in rotos_nota))
            self.assertTrue(any("nota-fantasma" in r for r in rotos_nota))

            res_sin_anclas = find_broken.escanear_vault(vault, validar_anclas=False)
            self.assertEqual(res_sin_anclas["total_rotos"], 1)

    def test_higiene_detecta_conflictos_en_dirs_ocultos_y_memory_grande(self) -> None:
        cfg_min = '{"version":"3.0","schema_base":{},"comun":{"tipos":[]},"vaults":{}}'
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "config.json").write_text(cfg_min, encoding="utf-8")
            (raiz / ".obsidian").mkdir()
            (raiz / ".obsidian" / "app.sync-conflict-20261204-004826-ABC.json").write_text(
                "{}", encoding="utf-8"
            )
            (raiz / ".opencode").mkdir()
            (raiz / ".opencode" / "agents.sync-conflict-20261204.json").write_text(
                "{}", encoding="utf-8"
            )
            res = check_sistema._cat_higiene(raiz)
            self.assertEqual(res["estado"], "FAIL")
            detalles = "\n".join(res["detalles"])
            self.assertIn(".obsidian/app.sync-conflict", detalles)
            self.assertIn(".opencode/agents.sync-conflict", detalles)

        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "config.json").write_text(cfg_min, encoding="utf-8")
            (raiz / "memory.md").write_text("x" * (51 * 1024), encoding="utf-8")
            res = check_sistema._cat_higiene(raiz)
            self.assertEqual(res["estado"], "WARN")
            self.assertTrue(any("memory.md" in d and "50 KB" in d for d in res["detalles"]))

    def test_repo_actual_pasa_check_agents_y_check_sistema(self) -> None:
        self.assertEqual(check_agents.main([]), 0)
        resultados = check_sistema.ejecutar(raiz=_esquema.RAIZ)
        self.assertEqual(set(resultados.keys()), set(check_sistema.CATEGORIAS))
        for cat, info in resultados.items():
            self.assertNotEqual(
                info["estado"], "FAIL", f"Categoría '{cat}' falló: {info['detalles']}"
            )


if __name__ == "__main__":
    unittest.main()
