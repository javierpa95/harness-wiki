# 📜 Scripts del harness — inventario canónico

Validadores deterministas: lo mecánico lo aplica un script, no la improvisación del modelo.
Leen los VALORES de `config.json` (raíz); las REGLAS viven en los contratos (`AGENTS.md`,
`index.md`). Solo stdlib — sin dependencias, corren con cualquier Python 3.

| Script | Qué hace | Cómo se llama | Cuándo corre |
|---|---|---|---|
| `check_schema.py` | Valida el frontmatter de todas las notas contra `config.json` (tipo, estado, campos obligatorios). `Problemas: {}` = limpio. Detecta vaults por `AGENTS.md` | `python .opencode/scripts/check_schema.py` · `--vault ejemplo` · `--out informe.json` | Tras escribir/editar notas en lote; al cerrar sesión; ad-hoc |
| `check_agents.py` | Integridad del harness: ficheros de la raíz, `config.json` válido, y en cada vault `AGENTS.md` + `index.md` + `log.md` presentes. La deriva de la doc la reporta como nota informativa (juzgar es del `harness-auditor`) | `python .opencode/scripts/check_agents.py` · `--vault ejemplo` | Al crear/renombrar un vault; al cerrar sesión |
| `find_broken.py` | Wikilinks rotos por vault: resuelve `[[nota]]`, `[[nota\|alias]]`, `[[nota#sección]]` y adjuntos, ignorando el código (como Obsidian) | `python .opencode/scripts/find_broken.py` · `--vault ejemplo` | Tras mover/renombrar notas; ad-hoc |

> **Regla:** script nuevo que se añada aquí entra a este README en la MISMA sesión
> (mismo ritual que `config.json` → contratos).
