---
updated: 2026-12-14
tags: [meta, skills, catalogo, harness]
---
# 📚 Catálogo de skills (`.opencode/skills/`)

Inventario canónico de skills activas. Lo comparten **OpenCode** (autodescubrimiento en
`.opencode/skills/`), **Antigravity / T3 Code** (espejo en `.agents/skills.json`) y **Claude
Code** (`CLAUDE.md` → `AGENTS.md`).

> **Regla de cautela:** una skill jubilada o absorbida **no se borra a ciegas**: se archiva en
> [`.opencode/skills-archivadas/`](../skills-archivadas/) con motivo explícito.

## Núcleo del harness (onboarding, config, memoria y alta)

| Skill | Cuándo cargarla |
|---|---|
| [`harness-guide`](harness-guide/SKILL.md) | Arranque limpio (`ejemplo/` o `agentes.json` sin modelos), *"quiero empezar"* o explicar cómo funciona el sistema (`references/primer-uso.md`) |
| [`harness-config`](harness-config/SKILL.md) | Configurar `agentes.json` + `sync_agentes.py`, `.opencode/` y permisos/trampa Windows, `.agents/` + `guard_pre_tool.py`, `CLAUDE.md`, MCP `vaultgraph` y T3 Code (`delegate_task` vs `t3_thread_launch`) |
| [`harness-memory`](harness-memory/SKILL.md) | Ritual de `memory.md` (`Decisiones vigentes` + `Registro` append-only), tipos cerrados y rotación con `memoria.py` |
| [`harness-proactive`](harness-proactive/SKILL.md) | Peticiones en lenguaje natural de humanos no técnicos (*"guarda esto"*, *"no sé dónde va"*): flujo completo y cero jerga |
| [`harness-profesor`](harness-profesor/SKILL.md) | Dudas puntuales sobre el harness o el repositorio (*"¿por qué X?"*, *"explícame Y"*) con ejemplos reales |
| [`create-vault`](create-vault/SKILL.md) | Ritual completo de creación o renombrado de un vault (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`, `config.json`, subagente `vault-*`) |
| [`create-skills`](create-skills/SKILL.md) | Capturar un flujo repetido como skill, mejorar una existente o archivar una skill sin uso |
| [`git-vault`](git-vault/SKILL.md) | Commits genéricos atómicos `tipo(ámbito)`, cierre de sesión (`cierre_sesion.py`) y reglas de seguridad Git (opcional, local-first) |

## Conocimiento y método

| Skill | Cuándo cargarla |
|---|---|
| [`llm-wiki`](llm-wiki/SKILL.md) | Filosofía del crecimiento con orden: por qué contrato + catálogo + registro + bandeja única |
| [`zettelkasten`](zettelkasten/SKILL.md) | Método opcional Zettelkasten / BASB: captura → literatura → zettel atómico, `madurez` (`semilla`/`brote`/`perenne`) y MOCs |

## Obsidian y extracción

| Skill | Cuándo cargarla |
|---|---|
| [`obsidian-basics`](obsidian-basics/SKILL.md) | Conceptos base de Obsidian y cómo mantener notas limpias y portables |
| [`obsidian-markdown`](obsidian-markdown/SKILL.md) | Sintaxis específica de Obsidian: wikilinks, callouts, embeds, propiedades |
| [`obsidian-bases`](obsidian-bases/SKILL.md) | Crear o editar vistas `.base` (tablas y filtros sobre propiedades YAML) |
| [`json-canvas`](json-canvas/SKILL.md) | Crear o editar tableros visuales `.canvas` |
| [`obsidian-cli`](obsidian-cli/SKILL.md) | Automatizar Obsidian desde terminal cuando el CLI oficial está activo |
| [`defuddle`](defuddle/SKILL.md) | Extraer contenido limpio en Markdown desde páginas web |

## Skills archivadas (`.opencode/skills-archivadas/`)

- `handoff` — sustituida por `CONTEXTO_ACTIVO.md` (3 casillas) + `TODO.md` + `cierre_sesion.py`.
- `zettelkasten-teoria` — absorbida en `zettelkasten`.
- `opencode-permissions` — absorbida en `harness-config`.
