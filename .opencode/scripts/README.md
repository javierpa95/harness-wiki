# 📜 Scripts del harness — inventario canónico

Validadores y utilidades deterministas en **Python 3.10+ (solo stdlib, cero dependencias)**.
Los valores cerrados del esquema viven en `config.json` (v3.0); las reglas en `AGENTS.md` y
`.opencode/rules/`.

| Script | Qué hace | Uso principal | Cuándo corre |
|---|---|---|---|
| `_esquema.py` | Motor único compartido del esquema YAML v3.0 (parser, validador, normalizador y exenciones). No es CLI: lo importan el resto de scripts y `guard_pre_tool.py` | *(módulo compartido)* | Importado por scripts |
| `check_schema.py` | Valida frontmatter v3.0 contra `config.json` con soporte de modo trinquete (`--ratchet`) e informe JSON (`--out`) | `python .opencode/scripts/check_schema.py --all` · `--vault ejemplo` · `--ratchet` · `--out informe.json` | Tras editar notas; al cerrar sesión |
| `nota.py` | Crea notas con YAML v3.0 válido, valida ficheros concretos, normaliza migraciones (alias, tipos EN, `estado` → `madurez`) y exporta tipos en JSON | `python .opencode/scripts/nota.py crear --vault ejemplo --titulo "Mi nota"` · `validar <ruta>` · `normalizar <ruta> --write` · `types-json` | Al crear o migrar notas |
| `memoria.py` | Consulta `Decisiones vigentes`, muestra cola reciente de `Registro` y rota entradas antiguas a una carpeta de archivo configurable | `python .opencode/scripts/memoria.py resumen` · `cola -n 15` · `rotar --mantener 25 --archivo _archivo/memoria` | Al arrancar sesión o al crecer `memory.md` |
| `todo.py` | Gestiona `TODO.md` de raíz y de vaults con control de caducidad (`>120 días`) | `python .opencode/scripts/todo.py --list` · `--add "Tarea" --ambito harness` · `--done "Tarea"` · `--check` | Al añadir/cerrar tareas y en revisión semanal |
| `find_broken.py` | Detector v2 de enlaces rotos: wikilinks, embeds/adjuntos, anclas `#sección`, enlaces Markdown locales y separadores Windows/POSIX | `python .opencode/scripts/find_broken.py` · `--vault ejemplo` · `--json` · `--no-anchors` | Tras mover o renombrar notas |
| `check_agents.py` | Integridad del harness: inventario mínimo raíz + vaults (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`), `CLAUDE.md` real y `AGENTS.md < 24 KB` | `python .opencode/scripts/check_agents.py` · `--vault ejemplo` | Al crear/renombrar vaults; al auditar |
| `check_sistema.py` | Diagnóstico integral modular en 8 categorías (`esquema`, `sync`, `legacy`, `plantillas`, `entorno`, `higiene`, `harness`, `enlaces`) | `python .opencode/scripts/check_sistema.py` · `--only esquema,enlaces` · `--json` | Auditoría general y cierre de fase |

## Tests automatizados

```bash
python -m unittest discover -s .opencode/scripts/tests -v
```

> **Regla:** todo script nuevo añadido a `.opencode/scripts/` se documenta en este `README.md` en
> la misma sesión.
