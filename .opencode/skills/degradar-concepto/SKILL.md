---
name: degradar-concepto
description: "Trigger: no lo entiendo, explícame desde cero, necesito más bases, me cuesta seguir, degrada el concepto. Explica en chat desde el suelo y destila a nota atómica."
license: MIT
compatibility: opencode, antigravity, claude-code
metadata:
  author: "harness-wiki"
  version: "2.0"
---

# degradar-concepto — bajar un concepto atascado al suelo

## Activation

El humano se atasca con un concepto de una escalera, un MOC o un tema («no lo entiendo»,
«necesito más bases», «no sé nada de esto», o repite el atasco en el mismo tema). También la
cargan los agentes antes de escribir una nota que asuma conceptos no construidos todavía.

## Hard Rules

- **Hilo rojo obligatorio:** todo ejemplo pasa por algo que el humano ya vive (su proyecto, su
  dominio o una nota de su vault). Jamás ejemplos abstractos de libro.
- **Cero jerga sin traducir:** cada término se define ANTES de usarse. Un término nuevo por
  frase, como máximo.
- **Una pregunta = un peldaño:** se degrada lo que bloquea, no la escalera entera; si el atasco
  es más profundo, pregunta antes de reescribir.
- **El chat enseña, el vault conserva:** ninguna explicación que costó una degradación se queda
  solo en chat.
- Empieza validando lo que el humano YA aceptó («vas bien: X es Y; falta Z»), nunca desde cero
  absoluto si medio suelo ya está construido.
- **Ejemplos realistas:** si el dato real no haría eso, el ejemplo tampoco; una objeción de
  realismo distrae del concepto.

## Decision Gates

| Situación | Acción |
|---|---|
| El concepto ya tiene nota atómica | Editar ADITIVO: sección nueva con el ejemplo/explicación (nunca sobrescribir) |
| El concepto no tiene nota | Crear zettel (YAML v3.0 y método de `zettelkasten`) y colgarlo del MOC, un peldaño por debajo del atasco |
| El concepto vive como ALIAS de otra nota | Vaciar los aliases al crear la nota dedicada (colisión de resolución de Obsidian) |
| La duda es "¿cómo funciona X?" | Demostrar la OPERACIÓN, no el resultado: ejecutarla a mano con números mínimos (3-12 datos, pares y conteos explícitos) en chat, y la misma en la nota |

## Execution Steps

1. Localiza la nota del concepto atascado y su MOC (o el índice del vault); léelos antes de
   explicar.
2. Explica en chat desde el suelo siguiendo las Hard Rules.
3. Destila a la nota: edición aditiva, o zettel nuevo con
   `nota.py crear --vault <vault> --titulo "..." --tipo zettel --madurez semilla` +
   sección `## Conexiones` con wikilinks `[[...]]` y línea en el MOC o en `<vault>/index.md`.
4. Verifica: enlaces resueltos (`find_broken.py --vault <vault>`), YAML completo
   (`check_schema.py --vault <vault>`), sin colisión de aliases.
5. Registra el cambio en `<vault>/log.md` (si el vault lo usa) y reporta en una línea: qué se
   explicó y qué quedó anclado en el vault.

## Output Contract

La respuesta al usuario incluye SIEMPRE la explicación completa (la nota es copia, no
sustituto) + una línea final de qué quedó anclado en el vault.

## References

- Reglas de nota: `.opencode/skills/zettelkasten/SKILL.md`
- Catálogo completo: `.opencode/skills/CATALOGO.md`
