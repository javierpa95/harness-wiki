---
updated: 2026-12-22
tags: [meta, raiz, harness, claude]
---
# CLAUDE.md — puntero para Claude Code

> **Fuente canónica:** [`AGENTS.md`](AGENTS.md). Este fichero es una copia mínima de arranque
> para Claude Code (no un symlink, para garantizar compatibilidad en Windows y worktrees). Si
> algo aquí contradice a `AGENTS.md`, **gana siempre `AGENTS.md`**.

## Al arrancar

1. Lee [`AGENTS.md`](AGENTS.md) y aplica su **§2 Tabla de carga condicional** (no leas todo el
   repositorio en consultas puntuales).
2. Usa [`index.md`](index.md) para enrutar cada tema a su vault y [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md)
   cuando necesites el foco activo de la sesión.
3. Si existe `ejemplo/` o [`agentes.json`](agentes.json) tiene modelos en `null` (o el usuario
   dice *"quiero empezar"* / `/start`), inicia el onboarding con
   `.opencode/skills/onboarding-profesor/SKILL.md` (4 etapas, 8 hitos y checklist).

## Innegociables rápidos

- **Idioma:** español (salvo que el fork defina otro).
- **Cero secretos** en notas o ficheros versionados (`.env*`, `_claves/`, `credentials/`, `_private/`, tokens, claves).
- **La raíz enruta; el conocimiento vive en cada vault** (`<vault>/`), nunca suelto en la raíz.
- **Nunca escribas ficheros vía shell** (`>`, `Set-Content`, `Out-File`, heredocs a fichero): usa
  siempre las herramientas nativas de edición/escritura del harness.
- **Una edición a la vez por fichero** y **cautela en refactor**: archiva antes de borrar.
- **Frontera de entrada:** `CAPTURA.md` es solo bandeja del humano; la deuda o tareas de agentes
  van a `TODO.md` (raíz) o `<vault>/TODO.md`.
- **Memoria transversal:** [`memory.md`](memory.md) tiene dos bloques (`## Decisiones vigentes`
  editable y `## Registro` append-only); ver `.opencode/rules/memoria.md`.
- **Esquema YAML v3.0:** lee valores cerrados de [`config.json`](config.json) y valida con
  `.opencode/scripts/check_schema.py` o `nota.py`.

## Configuración del harness sin selector de agente

Claude Code no tiene selector de agente primario como OpenCode (`obsidian` / `harness-expert`).
Cuando el usuario pregunte por configuración técnica del harness, permisos, `agentes.json`,
`.agents/`, hooks o scripts, carga directamente `.opencode/skills/harness-config/SKILL.md`.
Para explicar el sistema o hacer onboarding, carga `.opencode/skills/onboarding-profesor/SKILL.md`;
para arquitectura, repo público o proponer mejoras, carga `.opencode/skills/harness-sistema/SKILL.md`.
