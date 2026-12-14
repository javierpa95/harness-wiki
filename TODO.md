---
updated: 2026-12-14
tags: [meta, raiz, todo, deuda]
---
# TODO — tareas y deuda de la raíz (harness y transversal)

**Qué va aquí:** tareas estructuradas, mejoras pendientes y deuda técnica del **harness** o de
alcance **transversal** (scripts, contratos, migraciones, permisos, limpieza entre vaults).

> **Fronteras clave:**
> - **Tareas de un dominio concreto** → `<vault>/TODO.md`, nunca aquí.
> - **Ideas o recados rápidos del humano** → [`CAPTURA.md`](CAPTURA.md) (los agentes no vuelcan su
>   deuda en `CAPTURA.md`; la anotan aquí).
> - **Foco inmediato (1–3 prioridades en curso)** → [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md).

## Formato

Una línea por tarea, siempre con fecha de alta (`YYYY-MM-DD`) para controlar caducidad:

```markdown
- [ ] [YYYY-MM-DD] Acción concreta y verificable (#ambito)
```

Al completarla, mover a `## Completadas` marcando `[x]` y añadiendo fecha de cierre
(`(hecho YYYY-MM-DD)`). Gestión automatizable con `.opencode/scripts/todo.py` (`--add`, `--done`,
`--check`).

## Activas

- [ ] [2026-12-14] Completar onboarding inicial: configurar modelos en `agentes.json` y renombrar `ejemplo/` a tu primer vault (#onboarding)

## En espera / congeladas

_Sin tareas congeladas._

## Completadas

_Sin tareas completadas todavía._

## Regla de caducidad (120 días)

Toda tarea abierta con más de **120 días** (`todo.py --check`) se marca como deuda envejecida.
No se ignora ni se borra en silencio: se revisa con el humano para **ejecutar**, **replantear**
con nuevo alcance o **descartar** explícitamente.
