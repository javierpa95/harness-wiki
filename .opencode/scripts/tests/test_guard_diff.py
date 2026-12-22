#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests de guard_diff.py (stdlib unittest, repositorios git temporales)."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import guard_diff  # noqa: E402


def _git(repo: Path, *args: str) -> None:
    proc = subprocess.run(
        ["git", "-c", "core.quotepath=false", "-C", str(repo), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr or proc.stdout)


class TestGuardDiff(unittest.TestCase):
    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.repo = Path(self._td.name)
        _git(self.repo, "init", "-q")
        _git(self.repo, "config", "user.email", "test@example.com")
        _git(self.repo, "config", "user.name", "Test")
        _git(self.repo, "config", "commit.gpgsign", "false")
        (self.repo / "docs").mkdir()
        (self.repo / "otros").mkdir()
        (self.repo / "docs" / "a.md").write_text(
            "linea1\nlinea2\nlinea3\nlinea4\nlinea5\n", encoding="utf-8"
        )
        (self.repo / "otros" / "b.txt").write_text("hola\n", encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "init")

    def tearDown(self) -> None:
        self._td.cleanup()

    def test_cambio_dentro_de_allow(self) -> None:
        with (self.repo / "docs" / "a.md").open("a", encoding="utf-8") as fh:
            fh.write("linea6\n")
        res = guard_diff.evaluar(self.repo, ["docs/"])
        self.assertTrue(res["ok"], res["violaciones"])
        self.assertEqual(res["ficheros_tocados"], ["docs/a.md"])

    def test_fuera_de_allow(self) -> None:
        with (self.repo / "otros" / "b.txt").open("a", encoding="utf-8") as fh:
            fh.write("mas\n")
        res = guard_diff.evaluar(self.repo, ["docs/"])
        self.assertFalse(res["ok"])
        self.assertIn("fuera_de_allow", [v["tipo"] for v in res["violaciones"]])

    def test_zonas_rojas(self) -> None:
        (self.repo / ".env").write_text("SECRETO=1\n", encoding="utf-8")
        (self.repo / "_claves").mkdir()
        (self.repo / "_claves" / "k.txt").write_text("x\n", encoding="utf-8")
        (self.repo / "_private").mkdir()
        (self.repo / "_private" / "priv.md").write_text("x\n", encoding="utf-8")
        res = guard_diff.evaluar(self.repo, ["."])
        self.assertFalse(res["ok"])
        tipos = [v["tipo"] for v in res["violaciones"]]
        self.assertEqual(tipos.count("zona_roja"), 3)

    def test_no_delete(self) -> None:
        (self.repo / "docs" / "a.md").unlink()
        con = guard_diff.evaluar(self.repo, ["docs/"], no_delete=True)
        self.assertFalse(con["ok"])
        self.assertIn("borrado", [v["tipo"] for v in con["violaciones"]])
        sin = guard_diff.evaluar(self.repo, ["docs/"], no_delete=False)
        self.assertTrue(sin["ok"], sin["violaciones"])

    def test_max_deleted(self) -> None:
        (self.repo / "docs" / "a.md").write_text("linea1\n", encoding="utf-8")
        excesivo = guard_diff.evaluar(self.repo, ["docs/"], max_deleted=2)
        self.assertFalse(excesivo["ok"])
        self.assertIn("borrado_excesivo", [v["tipo"] for v in excesivo["violaciones"]])
        permitido = guard_diff.evaluar(self.repo, ["docs/"], max_deleted=10)
        self.assertTrue(permitido["ok"], permitido["violaciones"])

    def test_allow_moves_rename_limpio(self) -> None:
        _git(self.repo, "mv", "docs/a.md", "docs/a-renombrado.md")
        con = guard_diff.evaluar(self.repo, ["docs/"], no_delete=True, allow_moves=True)
        self.assertTrue(con["ok"], con["violaciones"])
        sin = guard_diff.evaluar(self.repo, ["docs/"], no_delete=True, allow_moves=False)
        self.assertFalse(sin["ok"])
        self.assertIn("borrado", [v["tipo"] for v in sin["violaciones"]])

    def test_base_ref(self) -> None:
        (self.repo / "docs" / "a.md").write_text("linea1\nlinea2\n", encoding="utf-8")
        _git(self.repo, "add", "-A")
        _git(self.repo, "commit", "-q", "-m", "segundo")
        res = guard_diff.evaluar(self.repo, ["docs/"], base="HEAD~1")
        self.assertTrue(res["ok"], res["violaciones"])
        self.assertIn("docs/a.md", res["ficheros_tocados"])


if __name__ == "__main__":
    unittest.main()
