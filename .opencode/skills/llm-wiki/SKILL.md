---
name: llm-wiki
description: "Trigger: llm-wiki, filosofía del wiki, por qué index y log, cómo crece un vault con orden, wiki para agentes, ¿dónde pongo esto?, cementerio de notas. La filosofía de una wiki que crece con orden para humanos y LLMs: contrato + catálogo + registro por vault, y el bucle por el que pasa toda pieza nueva."
license: Apache-2.0
compatibility: opencode
metadata:
  author: "Javier Peñate + opencode"
  version: "1.0"
---

# llm-wiki — la filosofía: crecer con orden

## Activation Contract

Cargarla para explicar (o decidir) POR QUÉ y CÓMO crece este wiki sin volverse un cementerio.
Las REGLAS de enrutamiento viven en `index.md` (Regla de oro); esta skill es el porqué.

## Hard Rules (los tres pilares de cada vault)

1. **`AGENTS.md` — el contrato**: cómo se trabaja ahí. Apunta, nunca copia. Gana el más profundo.
2. **`index.md` — el catálogo**: qué hay y dónde. El agente lo lee ANTES de trabajar: es su mapa.
3. **`log.md` — el registro**: qué pasó y cuándo, append-only. El pasado no se edita:
   se corrige con una línea nueva.

## El bucle de crecimiento (toda pieza nueva pasa por aquí)

1. **Entra** por `CAPTURA.md` (bandeja única) — nada suelto por otros sitios.
2. **Se enruta** con la Regla de oro: un dominio = su vault; lo transversal, a `memory.md`.
3. **Se escribe** en su vault, con YAML según `config.json` y enlazada a su MOC.
4. **Se registra**: `index.md` y `log.md` del vault actualizados; commit atómico.
5. **Crece sin romper**: un tema nuevo grande = vault nuevo con la skill `create-vault`,
   nunca una subcarpeta improvisada.

## Por qué esto es una wiki-para-LLMs

- El LLM no navega por memoria humana: **navega por los índices**. Si el index miente,
  el agente miente (y con autoridad).
- Valores cerrados en `config.json` + validadores deterministas = el agente no improvisa
  YAML ni estructura.
- **Una sola fuente de verdad**: duplicar es fabricar divergencia futura.
- Append-only en memoria y logs: el contexto del agente es el historial, y el historial
  no se reescribe.

## Anti-patrones (lo que mata el orden)

Conocimiento en la raíz · notas sin indexar · contratos desactualizados · capturas
dispersas · refactors sin ritual · un segundo fichero para lo que ya tiene su sitio.

## Output Contract

Explicar la filosofía en lenguaje humano, o auditar una pieza nueva contra este bucle.
Si algo no cumple, decirlo y proponer dónde iría — no forzarlo.

## References

- `index.md` de la raíz — la Regla de oro: el mapa real de dónde va cada cosa.
- `../create-vault/SKILL.md` — el ritual de alta de un vault nuevo.
- `../harness-memory/SKILL.md` — el ritual de `memory.md`.
