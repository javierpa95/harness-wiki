---
updated: 2026-09-19
tags: [meta, raiz, memoria]
---
# memory.md — decisiones transversales

Registro **append-only**: una línea por evento, con fecha. Lo escribe **solo el orquestador**
(`obsidian`); los subagentes no tocan este fichero.

**Qué entra aquí:** decisiones que cruzan más de un vault o que cambian *cómo trabajamos*
(cambios de harness, acuerdos de proceso, reglas nuevas). El conocimiento de un dominio va a su
vault, no aquí.

**Formato de cada entrada:**

```
## [AAAA-MM-DD] decisión | hallazgo
- Qué se decidió, por qué, y qué implica. Una línea por idea.
```

---

## [2026-09-15] harness | Arranque del sistema

- Se clona esta plantilla como raíz; la raíz enruta y cada vault de dominio guarda su conocimiento.
- Se adopta el patrón "un orquestador primario (`obsidian`) + un subagente por vault"; un subagente
  no re-delega (`task: deny`) y su `edit` está acotado a su carpeta.
- El contrato (cómo comportarse) vive en `AGENTS.md`; el catálogo (qué hay) en `index.md`. No se
  duplican.

## [2026-09-15] harness | Onboarding de primer uso

- El vault `ejemplo/` existe para ser RENOMBRADO, no borrado: en el primer arranque, el agente
  pregunta al humano qué quiere organizar y convierte `ejemplo/` en su primer vault (carpeta,
  subagente `vault-<slug>`, índices y registros).
- Guion de preguntas: skill `harness-guide` → *Primer uso*. Mecánica del renombrado: skill
  `create-vault` → *Modo renombrar*.

## [2026-09-19] harness | YAML determinista: valores cerrados en config.json

- Los VALORES cerrados del frontmatter (tipos, estados, campos) viven en `config.json` (raíz);
  los agentes lo leen y `check_schema.py` (.opencode/scripts/) valida de forma determinista.
  Añadir/cambiar un valor = editar config.json + documentar en el contrato en la MISMA sesión.
- El parser del validador acepta listas indentadas de Obsidian (`  - item`): chequear ítems de
  lista ANTES de descartar líneas indentadas.

## [2026-09-19] harness | Modo proactivo para humanos sin filosofía AI

- Skill `harness-proactive`: con un humano que no sabe nada de AI, el agente ejecuta de
  principio a fin (nota, YAML de config.json, índices, validador, commit) sin preguntar más de
  una vez y sin jerga. Mandato cargado en el prompt del orquestador `obsidian`.

## [2026-09-19] skills | Modo investigador y modo profesor

- `create-skills` v1.1: ante "¿cómo puedo hacer X?" (flujo repetible) el agente investiga
  PRIMERO (web, docs oficiales, APIs/context7), explica el proceso, y si se aprueba ejecuta una
  vez y captura el flujo como skill en la misma sesión.
- Skill `harness-profesor`: dudas puntuales sobre OpenCode, el harness o el repo, con ejemplos
  reales de los ficheros y fuentes citadas; explica, no edita.

## [2026-09-19] harness | Nombre del repo

- Al publicar, el repo se llamará `harness-wiki` y será público (pendiente: crear remote y push).
