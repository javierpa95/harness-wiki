---
updated: 2026-12-14
tags: [vault, ejemplo, indice]
---
# 📗 Vault `ejemplo/` — catálogo

Vault de arranque. Durante el onboarding (*"quiero empezar"*) se renombra a tu primer vault real.

## Notas

| Nota | Qué es |
|---|---|
| [Una nota de muestra](una-nota-de-muestra.md) | Ejemplo de nota v3.0 (`tipo`, `created`, `madurez`), wikilinks y callouts |

## Infraestructura del vault

- [`AGENTS.md`](AGENTS.md) — contrato local (solo lo que cambia respecto a la raíz).
- [`log.md`](log.md) — registro cronológico append-only.
- [`TODO.md`](TODO.md) — tareas y deuda propia del vault.

## Cómo se escribe aquí

- Enlaza notas del mismo vault con `[[wikilink]]`; para webs externas, `[texto](url)`.
- Toda nota nueva lleva al menos `tipo` y `created` (`YYYY-MM-DD`), según el perfil `comun` de
  `config.json` v3.0 (`madurez` en notas de conocimiento; `estado` solo en `tarea`, `proyecto` o
  `protocolo`). Valida con `.opencode/scripts/check_schema.py --vault ejemplo` o `nota.py`.
- Si un tema pertenece a otro dominio, enlaza o coordina con el orquestador en vez de duplicarlo.
