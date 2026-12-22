---
name: obsidian-basics
description: "Trigger: obsidian, qué es un vault, wikilink, grafo, propiedades, backlinks, notas, obsidian friendly, obsidian-friendly. Explica las bases de Obsidian a quien empieza y guía al agente para que su trabajo sea Obsidian-friendly (enlaces, frontmatter, nombres seguros, estructura)."
license: MIT
compatibility: opencode
metadata:
  author: "harness-wiki"
  version: "1.0"
---

# obsidian-basics — las bases de Obsidian y el trabajo obsidian-friendly

## Activation Contract

Úsala cuando el humano pregunte **qué es Obsidian / cómo funciona un vault**, o cuando vayas a
crear o editar notas y quieras que el resultado se lleve bien con Obsidian. NO es la sintaxis
avanzada (eso es `obsidian-markdown`) ni el harness (eso es `onboarding-profesor` / `harness-sistema`).

## Qué es Obsidian (30 segundos, para el humano)

- Un **vault** es una carpeta de ficheros `.md` en tu disco. Sin base de datos: todo es texto
  plano, portable y versionable con git.
- Obsidian renderiza esa carpeta: enlaces entre notas, grafo navegable, búsqueda, plantillas,
  plugins.
- El identificador de una nota es **su nombre de fichero**: renombrar fuera de la app rompe
  enlaces (renombrando desde Obsidian, los arregla solo).
- Es tuyo: sin nube obligatoria, sin formatos propietarios. Lo que escribes hoy lo leerás
  dentro de veinte años.

## Hard Rules (para el agente)

- **Wikilinks `[[nota]]`** para todo enlace interno; `[texto](url)` solo para webs. Nunca
  dupliques contenido entre notas: **enlaza**.
- **Frontmatter YAML válido** en cada nota (`title`, `tags`, `updated`): sin tabs, claves sin
  duplicar, listas con guiones.
- **Una idea por nota** (nota atómica) y nombre de fichero descriptivo: el nombre ES el enlace.
- **Nombres de fichero seguros**: nada de `# ^ [ ] | : * ? " < > \ /` (rompen wikilinks o
  Windows).
- **Toda nota nueva se da de alta en el `index.md` de su vault**; si el cambio es estructural,
  línea en el `log.md` del vault.
- **Cero carpetas huérfanas**: si creas una carpeta, o tiene `index.md` o tiene uso real.
- **Adjuntos** en carpeta dedicada (`adjuntos/`), embebidos con `![[fichero]]`.

## Decision Gates

| Situación | Acción |
|---|---|
| "¿Qué es Obsidian? ¿Cómo funciona?" | Explica la sección de arriba con ejemplos del vault del usuario, no con teoría |
| Nota nueva | Frontmatter + wikilinks + alta en el index del vault |
| Enlace en rojo (unresolved) | Crea la nota destino o corrige el nombre; nunca lo dejes pendiente |
| Nota que encaja en dos vaults | No duplicar: decidir con la Regla de oro y enlazar desde el otro lado |
| Sintaxis avanzada (embeds, callouts, Bases) | `obsidian-markdown` / `obsidian-bases` / `json-canvas` |

## Execution Steps

1. Antes de escribir: mira el `index.md` del vault destino (convenciones locales mandan).
2. Escribe la nota aplicando las Hard Rules.
3. **Enlaza**: 2-3 wikilinks a notas relacionadas; si la nota destino tiene sentido y no existe,
   créala (como stub con frontmatter) en vez de dejar el enlace rojo.
4. **Verifica** (si Obsidian está abierto): `obsidian unresolved` y `obsidian orphans` (CLI) —
   el objetivo es cero resultados.
5. Da de alta la nota en el `index.md` del vault.

## Output Contract

Devuelve: ruta de la nota, wikilinks creados (y stubs creados), resultado del chequeo de
enlaces, y el alta en el index.

## References

- `obsidian-markdown` — sintaxis completa (wikilinks, embeds, callouts, propiedades).
- `onboarding-profesor` — aprendizaje paso a paso del sistema (raíz, vaults, agentes, checklist).
- `harness-sistema` — arquitectura completa en 4 capas y mejora continua.
