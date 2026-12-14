---
updated: 2026-12-14
tags: [meta, raiz, captura, gtd]
---
# 📥 CAPTURA

> **La única regla: si está en tu cabeza, va aquí.** Sin pensar dónde va, sin formatear, sin culpa.
> El sistema ordena después; tú solo descargas.

## Cómo funciona (GTD mínimo)

1. **Tú escribes aquí** — una línea por cosa, `- [ ]` y las palabras justas. Nada más.
2. **El agente ordena luego** — dile *"ordena la captura"* y enruta cada cosa a su destino
   (Regla de oro de [`index.md`](index.md)), tachando lo procesado con fecha y destino.

## Frontera: personal vs trabajo de agentes

Esta distinción evita que tu bandeja personal se llene de ruido técnico:

| Qué es | Dónde va | Quién escribe |
|---|---|---|
| Ideas, recados, enlaces, pensamientos sueltos tuyos | **`CAPTURA.md`** (aquí) | **Solo el humano** |
| Tareas técnicas, auditorías o deuda del harness / transversal | [`TODO.md`](TODO.md) (raíz) | Humano o agentes |
| Tareas o deuda propia de un tema concreto | `<vault>/TODO.md` | Humano o `vault-*` |
| Los 1–3 frentes realmente activos hoy | [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md) | Humano u orquestador |
| Decisiones transversales ya tomadas | [`memory.md`](memory.md) | Solo orquestador |

**Regla dura:** los agentes **nunca** vuelcan aquí su deuda técnica, hallazgos de auditoría ni
recordatorios internos. `CAPTURA.md` pertenece exclusivamente al humano.

## Bandeja

- [ ] *(ejemplo: "idea: organizar mis lecturas de este año en un vault dedicado")*

## Procesado reciente

<!-- Al ordenar la captura, el agente mueve aquí los ítems resueltos con fecha y destino. -->

_Sin ítems procesados todavía._

---

> **Agentes:** `CAPTURA.md` es territorio exclusivo de entrada del humano.
> - **Nunca** añadas aquí tareas de agentes ni deuda técnica (eso va a `TODO.md` o `<vault>/TODO.md`).
> - Cuando el humano pida *"ordena la captura"*: lee cada línea pendiente de `## Bandeja`, enruta
>   cada ítem a su vault (delegando en `vault-*` si aplica), a `TODO.md` o a `memory.md` según la
>   Regla de oro, marca lo procesado con fecha y destino en `## Procesado reciente` y devuelve un
>   resumen claro.
> - **Nunca** crees notas sueltas en la raíz. Si un ítem es ambiguo o aún no tiene vault, déjalo en
>   `## Bandeja` anotado como pendiente de decisión y pregunta al humano antes de inventar un sitio.
