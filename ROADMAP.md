---
updated: 2026-12-22
tags: [meta, raiz, roadmap, harness]
---
# ROADMAP — evolución de Harness-Wiki

Este documento distingue qué pertenece al **núcleo ligero de v2.0** y qué se reserva como
**packs opcionales para v2.1+**. El objetivo es mantener la plantilla clonable, entendible y lista
para arrancar en menos de 10 minutos, sin cargar de inicio infraestructura que solo necesitan
usuarios avanzados.

## v2.0.0 — Arquitectura Multi-Harness Universal (en validación · 2026-12-16)

Detalle de cambios en [`CHANGELOG.md`](CHANGELOG.md). Lo que entrega esta versión sobre la
filosofía original (*la raíz enruta, los vaults guardan el conocimiento, local-first MIT*):

- **Contratos, foco y deuda:** `AGENTS.md` con tabla de carga condicional, `CLAUDE.md` mínimo no
  symlink, `CONTEXTO_ACTIVO.md` (3 casillas + regla de congelación), `TODO.md` en raíz y por
  vault, y `memory.md` en dos bloques (`Decisiones vigentes` + `Registro` append-only con
  rotación).
- **Motor determinista y esquema YAML v3.0:** `config.json` v3.0 genérico + motor compartido
  `_esquema.py`, `check_schema.py`, `nota.py`, `memoria.py`, `todo.py`, `find_broken.py` v2,
  `check_sistema.py` (8 categorías) y suite `unittest` (solo stdlib Python).
- **Búsqueda y grafo local:** `buscar.py` (FTS5 + grafo) y servidor MCP ligero `vaultgraph.py`
  (6 verbos locales: `estado`, `huecos`, `impacto`, `deuda`, `esquema`, `buscar`).
- **Multi-harness nativo:** OpenCode (`.opencode/`), Antigravity / T3 Code (`.agents/` +
  `guard_pre_tool.py`) y Claude Code (`CLAUDE.md`), alimentados por una fuente única de roles y
  modelos (`agentes.json` con `model: null` por defecto + `sync_agentes.py`).
- **Onboarding, sistema y experto unificados:** `onboarding-profesor` (`/start`, 4 etapas, 8 hitos y checklist), `harness-sistema` (mapa en 4 capas y mejora continua), `gate.py` + `guard_diff.py` y evolución de `opencode-expert` a `harness-expert` + skill `harness-config`.

---

## v2.1+ — Packs opcionales y extensiones previstas

Ninguno de estos bloques entra en v2.0 para evitar complejidad prematura. Están diseñados para
instalarse como **packs independientes (opt-in)** sobre cualquier instancia v2.0.

### 1. Tablero operativo (`_panel/`)
- **Qué será:** capa visual de solo lectura en Obsidian (Bases, vistas resumen y paneles de
  salud) para ver de un vistazo el estado de cada vault, tareas envejecidas (>120 días), notas
  sin enlazar, actividad reciente y métricas de `check_sistema.py`.
- **Por qué queda para v2.1+:** requiere que el usuario ya tenga varios vaults vivos y datos
  suficientes; en un arranque limpio añade ruido sin valor inmediato.
- **Principio de diseño:** nunca será fuente de verdad; leerá únicamente los índices, `TODO.md` y
  salidas deterministas de los scripts.

### 2. Evaluación automática de memoria (`eval_memoria.py`)
- **Qué será:** script de auditoría y métricas sobre `memory.md` y `CONTEXTO_ACTIVO.md`
  (detección de contradicciones entre `Decisiones vigentes` y `Registro`, decisiones duplicadas,
  pendientes sin cerrar, caducidad de casillas y presupuesto de tamaño de contexto).
- **Por qué queda para v2.1+:** solo aporta retorno cuando el historial acumulado lleva meses de
  uso real.

### 3. Pack multi-máquina y sincronización (Syncthing / Git)
- **Qué será:** guía y plantillas `.stignore` / exclusiones para replicar el repo entre varios
  equipos (escritorio, portátil, móvil) manteniendo fuera `.opencode/state/`, `_local/`,
  `_no-sync/` y resolviendo de forma segura archivos `*.sync-conflict-*`.
- **Por qué queda para v2.1+:** la plantilla base es estrictamente **local-first** y no debe
  asumir ninguna herramienta de sincronización.

### 4. Cabina avanzada para T3 Code
- **Qué será:** patrones avanzados de paralelismo con worktrees, flujos estructurados de
  revisión cruzada entre modelos (`delegate_task` vs `t3_thread_launch`), tareas programadas de
  higiene periódica y plantillas de handoff entre hilos.
- **Por qué queda para v2.1+:** en v2.0 ya se documenta el soporte base en `harness-expert` y
  `harness-config`; la cabina automatizada pertenece a usuarios con múltiples hilos concurrentes.

### 5. Automatización opt-in de Git y cierre de sesión
- **Qué será:** hooks locales opcionales (pre-commit ligero ejecutando `check_schema.py` y
  `sync_agentes.py --check`) y asistentes configurables sobre `cierre_sesion.py`.
- **Por qué queda para v2.1+:** Git sigue siendo recomendado pero opcional; activar hooks sin
  pedirlo rompería flujos simples.

---

## Criterio para promover algo al núcleo

Una capacidad solo pasa de pack opcional al núcleo si cumple las cuatro condiciones:
1. Aporta valor desde la **primera semana** de un usuario nuevo.
2. No añade dependencias externas (Python stdlib + Markdown plano).
3. Funciona de forma coherente en los harnesses soportados sin romper Windows ni POSIX.
4. Mantiene el arranque inicial por debajo de **10 minutos** y `AGENTS.md` por debajo de su
   presupuesto de tamaño (<24 KB).
