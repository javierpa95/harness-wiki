# Changelog

Todos los cambios relevantes de Harness-Wiki se documentan en este fichero. El formato sigue
[Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y el versionado semántico.

## [2.0.0] — en validación (2026-12-22 · sin tag hasta revisión)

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
- **Onboarding profesor y skill del sistema:** `onboarding-profesor` (+ comando `/start`) con
  4 etapas, 8 hitos esenciales, práctica real, checklist en `.opencode/progreso-aprendizaje.md`
  y modo duda puntual (sustituye y archiva `harness-guide` y `harness-profesor`), más
  `harness-sistema` (mapa vivo en 4 capas, repo oficial, issues y propuestas de mejora en dos
  carriles).
- **Experto unificado:** `harness-expert` (evolución de `opencode-expert`) y skill
  `harness-config` (absorbe `opencode-permissions`).
- **Gate único y scope guard:** `gate.py` (envuelve `check_sistema.py`, `check_agents.py`,
  `sync_agentes.py --check`, `find_broken.py` y `unittest`, con `--rapido`, `--vault` y
  `--json`, integrado en CI) y `guard_diff.py` (alcance permitido y zonas rojas).
- **Skills consolidadas y catálogo:** `.opencode/skills/CATALOGO.md`, `.agents/skills.json`,
  `zettelkasten` y `git-vault`; añadida `degradar-concepto` (baja un concepto atascado al suelo
  en el chat y lo destila a nota atómica); skills jubiladas archivadas en
  `.opencode/skills-archivadas/`.
- **Regla opcional de orquestación T3 Code:** `.agents/rules/t3-orquestacion.md`
  (`freshContext`, `[COMPACTABLE]`, subhilos efímeros, escritor único por fichero).
- **CI:** workflow de GitHub Actions para Linux y Windows (diagnóstico, integridad, sincronía,
  enlaces y tests).
- **Presentación y demo:** carpeta `presentacion/` con presentación HTML interactiva sin
  dependencias (`index.html`, 13 diapositivas: sistema global, LLM-Wiki, memoria, 17 skills
  activas, demo y cierre; publicada en <https://javierpa95.github.io/harness-wiki/> vía GitHub
  Pages y validación automática de versión contra `CHANGELOG.md` en `check_sistema.py` /
  `gate.py`), deck
  editable para Slides de Obsidian (`presentacion.md`), notas del ponente y checklist de
  grabación (`guion.md`), tema CSS opcional y guía de uso (`README.md`).

### Corregido

- Protección de `_claves/` alineada en `opencode.jsonc`, agentes con `edit: allow`,
  `guard_pre_tool.py`, `obsidian-guard/guard.mjs` y `guard_diff.py`; avisos de recarga
  actualizados a OpenCode V2 (`/reload`, `opencode debug config`).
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
