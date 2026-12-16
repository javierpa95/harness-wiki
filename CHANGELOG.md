# Changelog

Todos los cambios relevantes de Harness-Wiki se documentan en este fichero. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el versionado semántico.

## [2.0.0] — en validación (2026-12-16 · sin tag hasta revisión)

Primera versión **multi-harness** de Harness-Wiki. La filosofía no cambia (la raíz enruta, cada
vault guarda su conocimiento, local-first, MIT); cambia la infraestructura que la sostiene.

### Añadido

- **Contrato, foco y deuda:** tabla de carga condicional en `AGENTS.md`, `CLAUDE.md` (copia
  mínima no symlink para Claude Code), `CONTEXTO_ACTIVO.md` (3 casillas + congelación),
  `TODO.md` raíz y por vault con caducidad a 120 días, `memory.md` en dos bloques
  (`Decisiones vigentes` + `Registro` append-only con rotación) y `ROADMAP.md`.
- **Esquema YAML v3.0 y motor determinista:** `config.json` v3.0 con perfiles por vault, motor
  compartido `_esquema.py`, `nota.py` (crear/validar/normalizar), `check_schema.py` (con
  `--ratchet`), `memoria.py`, `todo.py`, `find_broken.py` v2 (adjuntos, anclas, Windows/POSIX),
  `check_sistema.py` (8 categorías), `check_agents.py`, `cierre_sesion.py` y suite `unittest`
  (solo stdlib Python).
- **Búsqueda y grafo local:** `buscar.py` (SQLite FTS5 + grafo de wikilinks, huecos, reindexado)
  y servidor MCP `vaultgraph.py` con 6 verbos (`estado`, `huecos`, `impacto`, `deuda`, `esquema`,
  `buscar`).
- **Multi-harness:** OpenCode (`.opencode/`), Antigravity / T3 Code (`.agents/` con
  `guard_pre_tool.py`, `run_mcp.py`, `skills.json`, reglas y plugin local) y Claude Code
  (`CLAUDE.md`), con fuente única de roles y modelos en `agentes.json` (`model: null` por
  defecto) + `sync_agentes.py`.
- **Guarda de runtime en OpenCode:** plugin `.opencode/plugins/obsidian-guard/` con
  `guard.mjs` (fallback fail-closed si Python falla) y delegación en `guard_pre_tool.py`.
- **Onboarding y experto unificados:** `harness-guide` + `references/primer-uso.md`,
  `harness-expert` (evolución de `opencode-expert`) y skill `harness-config` (absorbe
  `opencode-permissions`).
- **Skills consolidadas y catálogo:** `.opencode/skills/CATALOGO.md`, `.agents/skills.json`,
  `zettelkasten` y `git-vault`; skills jubiladas archivadas en `.opencode/skills-archivadas/`.
- **Regla opcional de orquestación T3 Code:** `.agents/rules/t3-orquestacion.md`
  (`freshContext`, `[COMPACTABLE]`, subhilos efímeros, escritor único por fichero).
- **CI:** workflow de GitHub Actions para Linux y Windows (diagnóstico, integridad, sincronía,
  enlaces y tests).
- **Presentación y demo:** carpeta `presentacion/` con deck editable para Slides de Obsidian
  (`presentacion.md`), notas del ponente y checklist de grabación (`guion.md`), tema CSS
  opcional y guía de uso (`README.md`).

### Corregido

- `estado_solo_para_tipos` incluye ahora solo tipos declarados en los perfiles (`tarea`,
  `proyecto`); se elimina la referencia huérfana a `protocolo`.
- `buscar.py` normaliza tildes y minúsculas en consultas, respeta `--reindex` combinado con
  `--huecos`/`--grafo` y entiende wikilinks escapados en tablas (`[[nota\|alias]]`).
- `check_sistema.py` detecta conflictos de sincronización también en `.obsidian/`, `.opencode/`
  y `.agents/` y avisa si `memory.md` supera 50 KB.
- `guard_pre_tool.py` acepta el formato `{toolCall: {name, args}}` que envía el plugin
  `obsidian-guard`.
- `vaultgraph.py` admite `--param clave=valor` para invocar verbos desde PowerShell sin comillas
  frágiles.
- La nota de muestra deja de estar huérfana de fábrica (`ejemplo/index.md` la enlaza).

## [1.x] — 2026-09-19 y anteriores

- Plantilla base mono-harness (OpenCode + Obsidian): contrato `AGENTS.md`, catálogo `index.md`,
  memoria append-only, esquema YAML v1, 3 scripts y 17 skills.
