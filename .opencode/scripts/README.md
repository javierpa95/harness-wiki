# 📜 Scripts del harness — inventario canónico

Validadores, búsqueda y utilidades deterministas en **Python 3.10+ (solo stdlib, cero
dependencias)**. Los valores cerrados viven en `config.json` (v3.0); los roles/modelos en
`agentes.json`; las reglas en `AGENTS.md` y `.opencode/rules/`.

| Script | Qué hace | Uso principal | Cuándo corre |
|---|---|---|---|
| `_esquema.py` | Motor único compartido del esquema YAML v3.0 (parser, validador, normalizador y exenciones) | *(módulo compartido)* | Importado por scripts y `guard_pre_tool.py` |
| `check_schema.py` | Valida frontmatter v3.0 contra `config.json` con soporte `--ratchet` e informe `--out` | `python .opencode/scripts/check_schema.py --all` · `--vault ejemplo` · `--ratchet` · `--out informe.json` | Tras editar notas; al cerrar sesión |
| `nota.py` | Crea notas v3.0, valida ficheros, normaliza migraciones (alias, tipos EN, `estado` → `madurez`) y exporta `types-json` | `python .opencode/scripts/nota.py crear --vault ejemplo --titulo "Mi nota"` · `validar <ruta>` · `normalizar <ruta> --write` · `types-json` | Al crear o migrar notas |
| `memoria.py` | Consulta `Decisiones vigentes`, cola reciente de `Registro` y rotación a carpeta de archivo configurable | `python .opencode/scripts/memoria.py resumen` · `cola -n 15` · `rotar --mantener 25 --archivo _archivo/memoria` | Al arrancar sesión o al crecer `memory.md` |
| `todo.py` | Gestiona `TODO.md` de raíz y vaults con control de caducidad (`>120 días`) | `python .opencode/scripts/todo.py --list` · `--add "Tarea" --ambito harness` · `--done "Tarea"` · `--check` | Al añadir/cerrar tareas y revisión semanal |
| `find_broken.py` | Detector v2 de enlaces rotos: wikilinks, adjuntos, anclas `#sección`, enlaces Markdown locales y rutas Windows/POSIX | `python .opencode/scripts/find_broken.py` · `--vault ejemplo` · `--json` · `--no-anchors` | Tras mover o renombrar notas |
| `buscar.py` | Búsqueda local SQLite FTS5 + grafo de wikilinks (`--grafo`, `--huecos`) con exclusiones desde `config.json` | `python .opencode/scripts/buscar.py "consulta"` · `--grafo nota` · `--huecos` · `--reindex` | Consultas puntuales y análisis de impacto |
| `sync_agentes.py` | Propaga modelos de `agentes.json` hacia `.opencode/agents/*.md` y detecta deriva | `python .opencode/scripts/sync_agentes.py --show` · `--dry-run` · `--check` | Tras editar `agentes.json` o crear agentes |
| `cierre_sesion.py` | Ejecuta validadores rápidos y propone commits atómicos agrupados por carpeta (Git opcional) | `python .opencode/scripts/cierre_sesion.py` · `--json` | Al cerrar sesión |
| `check_agents.py` | Integridad estructural raíz + vaults (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`), `CLAUDE.md` real y `AGENTS.md < 24 KB` | `python .opencode/scripts/check_agents.py` · `--vault ejemplo` | Al crear/renombrar vaults; al auditar |
| `check_sistema.py` | Diagnóstico integral modular en 8 categorías (`esquema`, `sync`, `legacy`, `plantillas`, `entorno`, `higiene`, `harness`, `enlaces`) | `python .opencode/scripts/check_sistema.py` · `--only esquema,enlaces` · `--json` | Auditoría general y cierre de fase |
| `gate.py` | Gate determinista único: agrupa `check_sistema.py`, `check_agents.py`, `sync_agentes.py --check`, `find_broken.py` y la suite `unittest` | `python -B .opencode/scripts/gate.py` · `--rapido` · `--vault ejemplo` · `--json` | Cierre de sesión y CI |
| `guard_diff.py` | Control de alcance y zonas rojas (`_claves/`, `_private/`, `credentials/`, `_local/`, `_no-sync/`, `.env*`, `.obsidian/`, `.git/`) para lotes autónomos | `python -B .opencode/scripts/guard_diff.py --allow RUTA` · `--no-delete` · `--max-deleted N` · `--base REF` | Revisión de cambios autónomos |

## Componentes relacionados (MCP y hooks)

- **`.opencode/mcp/vaultgraph.py`** — servidor MCP local (JSON-RPC 2.0 stdio) con 6 verbos:
  `estado`, `huecos`, `impacto`, `deuda`, `esquema`, `buscar` (también testable con `--call <verbo>`).
- **`.agents/scripts/run_mcp.py`** — lanzador portable de `vaultgraph.py` para Antigravity / T3 Code.
- **`.agents/scripts/guard_pre_tool.py`** — hook `PreToolUse` determinista (bloquea secretos,
  shell-write, `git init` en vaults, `git push --force`, YAML v3.0 inválido; pide `ask` en `rm`/`del`/`Remove-Item`).

## Tests automatizados

```bash
python -m unittest discover -s .opencode/scripts/tests -v
```

> **Regla:** todo script nuevo añadido a `.opencode/scripts/` se documenta en este `README.md` en
> la misma sesión.
