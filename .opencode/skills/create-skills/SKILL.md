---
name: create-skills
description: "Trigger: crear skill, modificar skill, nueva skill, editar SKILL.md, mejorar skill, enterrar skill, frontmatter, auditar skills, cómo puedo hacer X. Cómo se crean, modifican y entierran skills en este sistema — incluido el modo investigador de pregunta a skill."
license: MIT
compatibility: opencode
metadata:
  author: "harness-wiki"
  version: "1.1"
---

# create-skills — crear, modificar y enterrar skills

Las skills son **contexto**: su metadata se carga en cada sesión, así que solo se crean las
imprescindibles y se mantienen cortas. Aquí está el cómo, destilado del estándar oficial
(OpenCode + Anthropic) y de la práctica. Detalle: [`references/estandar.md`](references/estandar.md).

## Activation Contract

Úsala cuando haya que **crear una skill nueva**, **modificar/mejorar/auditar** una existente,
**enterrar** una que sobra, o tocar frontmatter/estructura/permisos de skills. NO para el
contenido de los vaults ni para configurar agentes/MCP (eso es `harness-config`).

## Hard Rules

- **Frontmatter: solo los 5 campos que OpenCode reconoce** — `name`, `description`, `license`,
  `compatibility`, `metadata` (mapa string→string). Cualquier otro campo se **ignora**.
- `name` = `^[a-z0-9]+(-[a-z0-9]+)*$` y **coincide con la carpeta**. `description` en una línea,
  **gatillos primero** (qué + cuándo), ≤250 caracteres.
- **`SKILL.md` corto** (objetivo ~450 tokens; tope duro ~1000). El detalle va a `references/`,
  `assets/` o `scripts/` — **nunca** al cuerpo.
- **Referencias a UN nivel** (SKILL.md → fichero; sin cadenas SKILL→a→b). Barras `/`, nunca `\`.
- Lo mecánico va a **`scripts/`** (se ejecutan, no se cargan: solo cuenta su salida).
- Las skills son **contexto global**: no crear dos para lo mismo; no crear para lo trivial.
- **No se borra: se entierra** con epitafio (en `memory.md`) y moviendo sus gatillos a la skill
  que los herede.

## Decision Gates

| Quiero… | Acción |
|---|---|
| Skill nueva | Copia `assets/plantilla-skill.md` → `skills/<name>/SKILL.md` (+ `references/`/`assets/`/`scripts/`) |
| Mejorar una | Lee su `SKILL.md`; saca lo largo a `references/`; resume; pásale la checklist |
| Enterrarla | Comprueba que nadie la hereda → mueve sus gatillos → borra la carpeta → epitafio en `memory.md` |
| Saber el estándar | [`references/estandar.md`](references/estandar.md) |
| Alguien pregunta "¿cómo puedo hacer X?" (flujo nuevo) | Modo investigador (abajo): investiga → explica → captura como skill |

## De pregunta a skill (modo investigador)

Cuando el humano pregunta **"¿cómo puedo hacer X?"** y X es un flujo que se repetirá:

1. **Investiga ANTES de responder.** Cómo lo resuelven otros (búsqueda web), docs oficiales de
   la herramienta, y las APIs/librerías implicadas (MCP `context7` si hay librería conocida).
   Nunca improvises un proceso técnico.
2. **Explica el proceso** en lenguaje humano: pasos, qué herramientas hacen falta, trampas y
   costes. Citando de dónde salió lo aprendido.
3. **Si el humano lo aprueba**: ejecuta el flujo una vez a mano y, en la MISMA sesión,
   captúralo como skill con los pasos de abajo. El sistema escala capturando flujos.

## Execution Steps

1. **¿Hace falta?** ¿El patrón se repite? ¿Otra skill lo cubre? Si no → no crear.
2. Nombre (minúsculas, guiones, = carpeta) + `description` (gatillos + qué/cuándo).
3. `SKILL.md` con las secciones **en orden**: Activation → Hard Rules → Decision Gates →
   Execution Steps → Output Contract → References.
4. Saca fuera lo que no sea instrucción: `references/` (docs), `assets/` (plantillas),
   `scripts/` (código).
5. **Verifica** con la checklist de `references/estandar.md`; define 2-3 evaluaciones si aplica.
6. Si toca el harness (paths, permisos, skills anidadas) → skill `harness-config`.
7. Anota el alta/cambio en `AGENTS.md` (raíz) y en `memory.md` si es estructural.

## Output Contract

Devuelve: rutas de los ficheros creados/editados + el frontmatter resultante + si hay que
reiniciar OpenCode (solo si cambió config) + el epitafio si se enterró algo + avisos de ambigüedad.

## References

- `references/estandar.md` — el estándar completo (OpenCode + Anthropic) y la checklist.
- `assets/plantilla-skill.md` — esqueleto de `SKILL.md`.
