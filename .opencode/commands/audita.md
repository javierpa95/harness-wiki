---
description: Lanza el auditor del harness: compara la documentación (index.md, AGENTS.md, contratos) contra la realidad de las carpetas.
---
Lanza el subagente `harness-auditor` para auditar el harness de esta raíz y de sus vaults.

Contraste a comprobar:

- Que cada carpeta de vault real está dada de alta en `index.md`, y que cada fila de la tabla
  existe de verdad.
- Que cada vault tiene su entrada de nacimiento en `memory.md`.
- Que hay un subagente `.opencode/agents/vault-<slug>.md` por cada vault, con `edit` acotado
  (con las variantes de Windows) y `task: deny`.
- Que los ficheros que cada contrato de vault promete (`AGENTS.md`, `index.md`, `log.md`) existen.

Devuelve el reporte con el formato del auditor (🔴 divergencias / 🟡 menores / ✅ coherente /
sugerencias). No corrijas nada: solo reporta.
