---
updated: 2026-12-14
tags: [vault, ejemplo, registro]
---
# log.md — registro del vault `ejemplo/`

Append-only: una línea por evento, con fecha, lo más nuevo arriba. No se reescribe la historia.

---

## [2026-12-14] migracion | Esquema YAML v3.0 y alta de TODO.md

- Se añade `TODO.md` al vault para completar el inventario mínimo v2 (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`).
- Se migra `una-nota-de-muestra.md` a YAML v3.0 (`created:`, `madurez: perenne`, sin `estado:`).

## [2026-09-15] vault | Nace el vault de ejemplo

- Se crea `ejemplo/` como vault de muestra del sistema; estructura: `AGENTS.md` + `index.md` + `log.md`.
- Se da de alta en `index.md` de la raíz y se crea el subagente `vault-ejemplo`.
