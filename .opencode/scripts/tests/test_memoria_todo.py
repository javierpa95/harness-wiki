#!/usr/bin/env python3
"""Tests unitarios para memoria.py y todo.py."""
from __future__ import annotations

import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import memoria  # noqa: E402
import todo  # noqa: E402


class TestMemoriaYTodo(unittest.TestCase):
    def test_memoria_rotacion_preserva_vigentes_y_cola(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            mem = raiz / "memory.md"
            entradas = "\n".join(
                f"- [2026-01-{i:02d}] decision | Decisión número {i}" for i in range(1, 11)
            )
            mem.write_text(
                "---\nupdated: 2026-12-14\n---\n# memory.md\n\n"
                "## Decisiones vigentes\n\n"
                "- Idioma español siempre.\n\n"
                "## Registro\n\n"
                + entradas
                + "\n",
                encoding="utf-8",
            )

            rc = memoria.main([
                "--file", str(mem), "rotar",
                "--mantener", "3", "--archivo", "_archivo/custom",
            ])
            self.assertEqual(rc, 0)

            nuevo = mem.read_text(encoding="utf-8")
            self.assertIn("- Idioma español siempre.", nuevo)
            data = memoria.parsear_memoria(nuevo)
            # 3 conservadas + 1 entrada harness de rotación
            self.assertEqual(len(data["entradas"]), 4)
            archivos = list((raiz / "_archivo" / "custom").glob("memory-archivo-*.md"))
            self.assertEqual(len(archivos), 1)
            archivado = archivos[0].read_text(encoding="utf-8")
            self.assertIn("Decisión número 1", archivado)
            self.assertIn("Decisión número 7", archivado)
            self.assertNotIn("Decisión número 8", archivado)

    def test_todo_add_done_y_caducidad_120_dias(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            tp = raiz / "TODO.md"
            hace_130 = (date.today() - timedelta(days=130)).isoformat()
            tp.write_text(
                "---\nupdated: 2026-12-14\n---\n# TODO\n\n"
                "## Activas\n\n"
                f"- [ ] [{hace_130}] Tarea muy vieja (#higiene)\n\n"
                "## Completadas\n\n"
                "_Sin tareas completadas todavía._\n",
                encoding="utf-8",
            )

            # check debe fallar por tarea >120d
            self.assertEqual(todo.main(["--raiz", str(raiz), "--file", str(tp), "--check"]), 1)

            # añadir tarea reciente
            self.assertEqual(
                todo.main([
                    "--raiz", str(raiz), "--file", str(tp),
                    "--add", "Nueva tarea fresca", "--ambito", "harness",
                ]),
                0,
            )

            # completar la vieja -> check debe volver a pasar
            self.assertEqual(
                todo.main(["--raiz", str(raiz), "--file", str(tp), "--done", "muy vieja"]),
                0,
            )
            self.assertEqual(todo.main(["--raiz", str(raiz), "--file", str(tp), "--check"]), 0)
            contenido = tp.read_text(encoding="utf-8")
            self.assertIn("- [x]", contenido)
            self.assertIn("Nueva tarea fresca (#harness)", contenido)


if __name__ == "__main__":
    unittest.main()
