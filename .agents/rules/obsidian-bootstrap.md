---
updated: 2026-12-22
tags: [meta, agents, bootstrap, multi-harness]
---
# Bootstrap para Antigravity / T3 Code

Regla de arranque para sesiones ejecutadas sobre `.agents/` (Antigravity / T3 Code).
El contrato canónico es [`AGENTS.md`](../../AGENTS.md): si algo diverge, **gana `AGENTS.md`**.

## 1. Al arrancar

1. Aplica **`AGENTS.md` §2 (tabla de carga condicional)**: no leas todo el repo en consultas
   puntuales.
2. **Detección de arranque limpio:** si existe `ejemplo/` o [`agentes.json`](../../agentes.json)
   tiene modelos en `null` (o el usuario dice *"quiero empezar"* / `/start`), ofrece el
   onboarding guiado cargando `.opencode/skills/onboarding-profesor/SKILL.md` (4 etapas, 8 hitos
   y checklist en `.opencode/progreso-aprendizaje.md`). Para mapa vivo y mejora continua, carga
   `.opencode/skills/harness-sistema/SKILL.md`.
3. Para consultas rápidas del grafo, deuda o búsqueda, prefiere el servidor MCP local
   `vaultgraph` (`estado`, `huecos`, `impacto`, `deuda`, `esquema`, `buscar`) o los scripts de
   `.opencode/scripts/`.

## 2. Equivalencia de roles en Antigravity / T3 Code

- **Sin selector de agente primario:** cuando el usuario pida configuración técnica
  (`agentes.json`, permisos, `.opencode/`, `.agents/`, `guard_pre_tool.py`, `CLAUDE.md`, T3 Code),
  carga `.opencode/skills/harness-config/SKILL.md`.
- **En T3 Code:**
  - Usa `delegate_task` para delegar una subtarea acotada, usar otro modelo/proveedor o trabajar
    en un worktree aislado (`isolation: "worktree"`).
  - Usa `t3_thread_launch` / `create_threads` **solo** cuando el usuario pida explícitamente
    abrir un hilo independiente nuevo.
- **Hilos y worktrees:** si trabajas con varios hilos en T3 Code, aplica
  [`.agents/rules/t3-orquestacion.md`](t3-orquestacion.md) (hilos fijos, `freshContext`,
  subhilos efímeros, escritor único por fichero).
- **Límites de seguridad (respaldados por `.agents/scripts/guard_pre_tool.py`):**
  - Bloqueado: `.env*`, `_claves/`, `credentials/`, `_private/`, `_local/`, `_no-sync/`, escritura por shell,
    `git init` dentro de vaults, `git push --force`, y notas con YAML v3.0 inválido.
  - Requiere confirmación: borrados destructivos (`rm`, `del`, `Remove-Item`).
- **Fronteras limpias:** `CAPTURA.md` es solo del humano; la deuda técnica va a `TODO.md` o
  `<vault>/TODO.md`; el foco activo (máx. 3) a `CONTEXTO_ACTIVO.md`; las decisiones duraderas a
  `memory.md` (`Decisiones vigentes` + `Registro`).
