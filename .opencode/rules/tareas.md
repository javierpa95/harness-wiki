---
updated: 2026-12-14
tags: [meta, rules, tareas, todo]
---
# Regla de tareas y deuda (`TODO.md`)

Complementa `AGENTS.md` §7 y `.opencode/scripts/todo.py`.

## 1. Dónde vive cada tarea

| Tipo de tarea | Fichero | Quién escribe |
|---|---|---|
| Harness, scripts, contratos o mejoras transversales | [`TODO.md`](../../TODO.md) (raíz) | Humano u orquestador |
| Deuda o tareas propias de un dominio concreto | `<vault>/TODO.md` | Humano o subagente `vault-*` |
| Ideas rápidas sin clasificar del humano | [`CAPTURA.md`](../../CAPTURA.md) | **Solo el humano** |
| Los 1–3 frentes activos ahora mismo | [`CONTEXTO_ACTIVO.md`](../../CONTEXTO_ACTIVO.md) | Humano u orquestador |

**Regla dura:** los agentes nunca anotan tareas propias ni hallazgos de auditoría en
`CAPTURA.md`.

## 2. Formato obligatorio

Toda tarea abierta lleva fecha de alta ISO (`YYYY-MM-DD`) y un ámbito opcional `#ambito`:

```markdown
- [ ] [2026-12-14] Revisar enlaces de notas antiguas (#higiene)
```

Al completarla, se marca `[x]`, se añade `(hecho YYYY-MM-DD)` y pasa a `## Completadas`.

## 3. Operación con `todo.py` y caducidad (>120 días)

```bash
python .opencode/scripts/todo.py --add "Descripción" --ambito harness
python .opencode/scripts/todo.py --vault ejemplo --add "Ampliar nota de muestra"
python .opencode/scripts/todo.py --done "Descripción"
python .opencode/scripts/todo.py --check
```

- Toda tarea abierta que supere **120 días** (`todo.py --check`) se marca como deuda envejecida.
- Nunca se borra en silencio: se presenta al humano para decidir entre **ejecutar**, **replantear**
  o **descartar** explícitamente.
