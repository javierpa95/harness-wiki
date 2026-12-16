---
updated: 2026-12-16
tags: [meta, agents, t3, orquestacion, multi-harness]
trigger: always_on
description: Operativa en T3 Code — hilos fijos, freshContext, subhilos efímeros y propiedad de ficheros.
---
# Orquestación en T3 Code (capa runtime)

Regla opcional para quien use **T3 Code** con varios hilos. El contrato canónico sigue siendo
[`AGENTS.md`](../../AGENTS.md): nada de lo específico de T3 se escribe en `AGENTS.md` ni en las
notas de conocimiento.

## 1. Hilos fijos y subhilos efímeros

- **Hilos fijos (fijados con `pin`):** define 1 orquestador y, si lo necesitas, un hilo por frente
  (p. ej. sistema, trabajo, vida). No dupliques hilos fijos.
- **Subhilos de tarea:** efímeros, con nombre `<Proyecto>: <entregable>`; se crean para trabajo
  que vas a iterar con el humano y se archivan/cierran al terminar.

## 2. `freshContext: true` (mismo hilo, mesa limpia)

- **Cuándo:** al cerrar un bloque, con `≥150` ítems en `t3_thread_list`, `≥15–20` turnos o `≥2`
  búsquedas pesadas. Nunca a mitad de una iteración viva.
- **Antes:** destila el estado a Markdown (los hechos importantes van a `CONTEXTO_ACTIVO.md`,
  `TODO.md` o `memory.md`, no al relevo).
- **Relevo perezoso:** al cerrar un bloque deja una marca
  `[COMPACTABLE] Estado en <ruta>. Próximo encargo: freshContext: true.` No te auto-encolezcas:
  el orquestador envía el siguiente encargo real con `freshContext: true` + un relevo de ≤8
  líneas.

## 3. Canales y callbacks

- **Estado en Markdown** (Obsidian): es la fuente de verdad; los hilos no se sincronizan por
  chat.
- **Pull bajo demanda:** al retomar, `t3_thread_list` + leer solo los hilos con `updatedAt`
  reciente.
- **Un único callback ≤3 líneas** al hilo padre al cerrar un bloque. Nada de mensajes por cada
  paso intermedio.

## 4. Delegación

- Trabajo cerrado donde solo quieres el resultado → **`delegate_task`** (devuelve el resultado
  automáticamente al padre).
- Frente vivo donde el humano va a iterar → **subhilo top-level** (`t3_thread_launch` /
  `create_threads`) solo si el humano lo pide; usa ficheros disjuntos y un entregable en
  Markdown; al cerrar, `settle`/`archive`.

## 5. Escritor único por fichero

Define qué hilo o rol escribe cada zona (raíz/transversal, infraestructura del harness, cada
vault) para evitar carreras de sincronización. Si dos frentes comparten carpeta, asígnala a uno
solo.

## 6. Frontera agnóstica

Cero nombres de herramientas de T3 Code en `AGENTS.md` raíz ni en notas de conocimiento. Lo
específico de T3 vive en `.agents/` y en la skill `harness-config`.
