#!/usr/bin/env python3
"""Tests unitarios para _esquema.py, check_schema.py y nota.py."""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import _esquema  # noqa: E402
import check_schema  # noqa: E402
import nota  # noqa: E402


class TestEsquemaYNota(unittest.TestCase):
    def setUp(self) -> None:
        self.cfg = _esquema.cargar_config()

    def test_parse_y_validar_nota_valida(self) -> None:
        texto = (
            "---\n"
            "title: Mi zettel\n"
            "tipo: zettel\n"
            "created: 2026-12-14\n"
            "madurez: semilla\n"
            "tags: [estudio, prueba]\n"
            "---\n# Mi zettel\n"
        )
        res = _esquema.validar_texto(texto, self.cfg, vault_name="ejemplo", es_nueva=True)
        self.assertEqual(res["errores"], [])
        self.assertEqual(res["avisos"], [])
        self.assertEqual(res["datos"]["tags"], ["estudio", "prueba"])

    def test_estado_solo_para_tipos_accionables(self) -> None:
        texto_mal = "---\ntipo: zettel\ncreated: 2026-12-14\nestado: pendiente\n---\n"
        res_mal = _esquema.validar_texto(texto_mal, self.cfg, vault_name="ejemplo")
        codigos = {e["codigo"] for e in res_mal["errores"]}
        self.assertIn("estado_no_permitido", codigos)

        texto_bien = "---\ntipo: tarea\ncreated: 2026-12-14\nestado: en-curso\n---\n"
        res_bien = _esquema.validar_texto(texto_bien, self.cfg, vault_name="ejemplo")
        self.assertEqual(res_bien["errores"], [])

    def test_estado_solo_para_tipos_son_tipos_declarados(self) -> None:
        permitidos = set(self.cfg.get("schema_base", {}).get("estado_solo_para_tipos", []))
        self.assertTrue(permitidos, "estado_solo_para_tipos no puede estar vacío")
        perfiles = [v for v in self.cfg.values() if isinstance(v, dict) and "tipos" in v]
        self.assertTrue(perfiles, "debe existir al menos un perfil con tipos")
        for perfil in perfiles:
            tipos = set(perfil.get("tipos", []))
            self.assertTrue(
                permitidos <= tipos,
                f"estado_solo_para_tipos contiene tipos no declarados en el perfil: "
                f"{sorted(permitidos - tipos)}",
            )

    def test_claves_prohibidas_y_mayusculas(self) -> None:
        texto = "---\ntype: zettel\nFecha: 2026-12-14\nMiClave: valor\n---\n"
        res = _esquema.validar_texto(texto, self.cfg)
        codigos = {e["codigo"] for e in res["errores"]}
        self.assertIn("clave_prohibida", codigos)
        self.assertIn("clave_mayuscula", codigos)

    def test_fecha_legacy_aviso_en_existente_y_error_en_nueva(self) -> None:
        texto = "---\ntipo: zettel\nfecha: 2026-01-10\n---\n"
        res_exist = _esquema.validar_texto(texto, self.cfg, es_nueva=False)
        self.assertEqual(res_exist["errores"], [])
        self.assertEqual(res_exist["avisos"][0]["codigo"], "fecha_legacy")

        res_nueva = _esquema.validar_texto(texto, self.cfg, es_nueva=True)
        self.assertIn("sin_created", {e["codigo"] for e in res_nueva["errores"]})

    def test_normalizar_migra_alias_tipo_y_madurez(self) -> None:
        datos = {
            "type": "note",
            "status": "permanente",
            "fecha": "2026-05-01",
            "tags": "uno, dos",
        }
        nuevo, cambios = _esquema.normalizar_datos(datos, self.cfg)
        self.assertEqual(nuevo["tipo"], "zettel")
        self.assertEqual(nuevo["created"], "2026-05-01")
        self.assertEqual(nuevo["madurez"], "perenne")
        self.assertNotIn("estado", nuevo)
        self.assertEqual(nuevo["tags"], ["uno", "dos"])
        self.assertTrue(cambios)
        res = _esquema.validar_datos(nuevo, self.cfg, es_nueva=True)
        self.assertEqual(res["errores"], [])

    def test_cli_nota_crear_validar_normalizar_y_ratchet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            (raiz / "config.json").write_text(
                (_esquema.RAIZ / "config.json").read_text(encoding="utf-8"), encoding="utf-8"
            )
            vault = raiz / "demo"
            vault.mkdir()
            (vault / "AGENTS.md").write_text("---\nupdated: 2026-12-14\n---\n", encoding="utf-8")

            # crear nota válida
            rc = nota.main([
                "--raiz", str(raiz), "crear",
                "--vault", "demo", "--titulo", "Nota de Prueba", "--tipo", "zettel",
            ])
            self.assertEqual(rc, 0)
            creada = vault / "nota-de-prueba.md"
            self.assertTrue(creada.is_file())

            # validar
            rc_val = nota.main(["--raiz", str(raiz), "validar", str(creada), "--nueva"])
            self.assertEqual(rc_val, 0)

            # ratchet inicial (0 errores)
            ratchet_file = raiz / "ratchet.json"
            rc_r1 = check_schema.main([
                "--raiz", str(raiz), "--all", "--ratchet", str(ratchet_file),
            ])
            self.assertEqual(rc_r1, 0)
            self.assertEqual(
                json.loads(ratchet_file.read_text(encoding="utf-8"))["errores_por_vault"]["demo"], 0
            )

            # introducir nota rota -> ratchet debe fallar
            rota = vault / "rota.md"
            rota.write_text("---\ntype: note\nestado: permanente\nfecha: 2026-01-01\n---\n# Rota\n", encoding="utf-8")
            rc_r2 = check_schema.main([
                "--raiz", str(raiz), "--all", "--ratchet", str(ratchet_file),
            ])
            self.assertEqual(rc_r2, 1)

            # normalizar con --write arregla la nota -> vuelve a pasar
            rc_norm = nota.main(["--raiz", str(raiz), "normalizar", str(rota), "--write"])
            self.assertEqual(rc_norm, 0)
            rc_r3 = check_schema.main([
                "--raiz", str(raiz), "--all", "--ratchet", str(ratchet_file),
            ])
            self.assertEqual(rc_r3, 0)


if __name__ == "__main__":
    unittest.main()
