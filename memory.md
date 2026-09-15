---
updated: 2026-09-15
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
