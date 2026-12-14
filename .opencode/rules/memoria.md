---
updated: 2026-12-14
tags: [meta, rules, memoria, harness]
---
# Regla de memoria transversal (`memory.md`)

Esta regla detalla cómo mantener [`memory.md`](../../memory.md) legible, fiel y acotado a lo largo
del tiempo. Complementa `AGENTS.md` §5 y la skill `harness-memory`.

## 1. Dos bloques con reglas distintas

`memory.md` se divide siempre en dos secciones con contratos opuestos:

| Bloque | Mutabilidad | Propósito |
|---|---|---|
| `## Decisiones vigentes` | **Editable y limpio** | Foto actual de las decisiones activas, una línea por decisión. Permite leer el estado vigente en segundos sin recorrer todo el historial. |
| `## Registro` | **Estrictamente append-only** | Trazabilidad cronológica. Nunca se editan ni se borran líneas pasadas; corregir es añadir una línea nueva que cite la fecha corregida. |

### Regla de sincronía entre bloques

- Si se toma una decisión nueva que sigue activa → añadir entrada en `## Registro` **y** una línea
  concisa en `## Decisiones vigentes`.
- Si una decisión anterior se modifica o se revoca → añadir entrada `decision` o `resuelto` en
  `## Registro` citando la fecha original **y** actualizar o retirar la línea correspondiente en
  `## Decisiones vigentes`.
- Si una entrada es un evento puntual que no fija norma permanente (por ejemplo un `aprendizaje`
  menor o un `resuelto` histórico) → solo va en `## Registro`.

## 2. Formato del Registro (append-only)

Cada línea sigue este formato exacto para que sea legible por humanos y parseable por
`.opencode/scripts/memoria.py`:

```markdown
- [YYYY-MM-DD] tipo | resumen concreto y accionable
```

### Tipos cerrados

| Tipo | Cuándo usarlo |
|---|---|
| `decision` | Elección de arquitectura, convención o criterio de trabajo entre sesiones. |
| `acuerdo` | Pacto explícito entre humano y agente sobre forma de colaborar o estilo. |
| `harness` | Cambio estructural en agentes, permisos, hooks, scripts, esquema o multi-harness. |
| `aprendizaje` | Patrón validado, trampa técnica descubierta o lección que evita repetir errores. |
| `pendiente` | Decisión transversal aplazada o seguimiento abierto que requiere cierre futuro. |
| `resuelto` | Cierre de un `pendiente` o rectificación de una entrada anterior (citar `[YYYY-MM-DD]`). |

### Reglas de escritura

1. **Quién escribe:** solo el orquestador (`obsidian`, o el agente activo en harnesses sin
   subagentes dedicados). Los subagentes `vault-*` nunca editan `memory.md`.
2. **Cuándo escribir:** en la **misma sesión** en que se toma la decisión. Nunca posponerlo.
3. **Qué NO entra aquí:**
   - Conocimiento de dominio → `<vault>/`.
   - Actividad diaria de un vault → `<vault>/log.md`.
   - Foco temporal de la semana → `CONTEXTO_ACTIVO.md`.
   - Tareas ejecutables paso a paso → `TODO.md` o `<vault>/TODO.md`.
   - Secretos o credenciales → **nunca**.

## 3. Lectura eficiente y rotación

Un `memory.md` que crece sin límite encarece el arranque de cada sesión. Para mantenerlo ligero:

- **Lectura habitual:** en consultas puntuales no hace falta leerlo; al arrancar una sesión de
  trabajo o antes de proponer cambios transversales, basta leer `## Decisiones vigentes` más la
  cola reciente de `## Registro` (`memoria.py resumen` o `memoria.py cola`).
- **Umbral de rotación:** cuando `## Registro` supere ~120 entradas (o ~15 KB) o al cerrar un
  ciclo anual, rotar las entradas antiguas con `.opencode/scripts/memoria.py rotar`.
- **Mecánica de rotación:**
  1. `## Decisiones vigentes` **nunca se rota**: permanece siempre íntegro en `memory.md`.
  2. Las últimas N entradas recientes (por defecto 25) permanecen en `## Registro` para
     continuidad inmediata.
  3. Las entradas más antiguas se mueven a la carpeta de archivo configurable (por defecto
     `_archivo/memoria/`, o la ruta indicada con `--archivo`), en un fichero fechado
     (`memory-YYYY.md` o `memory-archivo-YYYY-MM.md`).
  4. Al rotar, se añade una línea `harness` en `## Registro` indicando cuántas entradas se
     archivaron y en qué fichero quedaron.
- **Nunca borrar historial al rotar:** rotar es mover a archivo, jamás destruir trazabilidad.
