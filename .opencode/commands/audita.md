---
description: Lanza el auditor del harness: compara la documentación (index.md, AGENTS.md, contratos) contra la realidad de las carpetas.
---
Lanza el subagente `harness-auditor` para auditar el harness de esta raíz y de sus vaults.

Contraste a comprobar:

- Que `python .opencode/scripts/check_sistema.py` y `python .opencode/scripts/sync_agentes.py --check` pasan sin fallos.
- Que cada carpeta de vault real está dada de alta en `index.md` y `config.json -> vaults`, y cada fila de la tabla existe de verdad.
- Que cada vault tiene los 4 ficheros mínimos (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`) y su subagente `.opencode/agents/vault-<slug>.md` con `edit` acotado (variantes POSIX/Windows) y `task: deny`.
- Que `CLAUDE.md` (no symlink), `.agents/`, `CONTEXTO_ACTIVO.md` y `memory.md` (dos bloques) son coherentes.

Devuelve el reporte con el formato del auditor (🔴 divergencias / 🟡 menores / ✅ coherente /
sugerencias). No corrijas nada: solo reporta.
