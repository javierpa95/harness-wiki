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
