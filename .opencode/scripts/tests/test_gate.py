#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests de gate.py (siempre con --rapido para evitar recursión sobre unittest)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
RAIZ = SCRIPTS.parent.parent
GATE = SCRIPTS / "gate.py"


def _correr_gate(*args: str) -> tuple[int, dict]:
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(
        [sys.executable, "-B", str(GATE), *args],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
        timeout=60,
    )
    return proc.returncode, json.loads(proc.stdout)


class TestGate(unittest.TestCase):
    def test_gate_rapido_json_ok(self) -> None:
        rc, data = _correr_gate("--rapido", "--json")
        self.assertEqual(rc, 0, data)
        self.assertTrue(data["ok"])
        self.assertEqual(data["pasados"], 4)
        self.assertEqual(data["total"], 4)
        self.assertEqual(
            [c["id"] for c in data["checks"]],
            ["sistema", "agentes", "sync", "enlaces"],
        )

    def test_gate_rapido_vault_ejemplo_ok(self) -> None:
        rc, data = _correr_gate("--rapido", "--vault", "ejemplo", "--json")
        self.assertEqual(rc, 0, data)
        self.assertTrue(data["ok"])
        self.assertEqual(data["pasados"], 4)
        self.assertEqual(data["total"], 4)
        self.assertEqual(
            [c["id"] for c in data["checks"]],
            ["esquema", "agentes", "sync", "enlaces"],
        )

    def test_gate_rapido_vault_inexistente_falla(self) -> None:
        rc, data = _correr_gate("--rapido", "--vault", "no-existe", "--json")
        self.assertEqual(rc, 1)
        self.assertFalse(data["ok"])


if __name__ == "__main__":
    unittest.main()
