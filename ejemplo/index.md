---
updated: 2026-09-19
tags: [vault, ejemplo, indice]
---
# 📗 Vault `ejemplo/` — catálogo

Vault de muestra. Aquí iría el conocimiento del dominio que le des.

## Notas

| Nota | Qué es |
|------|--------|
| [Una nota de muestra](una-nota-de-muestra.md) | Ejemplo de cómo se ve una nota con wikilinks y propiedades |

## Registro

- [`log.md`](log.md) — append-only: qué se ha hecho en este vault, una línea por evento.

## Cómo se escribe aquí

- Enlaza notas del mismo vault con `[[wikilink]]`; para webs externas, `[texto](url)`.
- Toda nota lleva frontmatter: `title`, `tipo`, `updated`, `tags` — los valores cerrados
  (`tipo`, `estado`) salen de `config.json` (raíz) y el script `.opencode/scripts/check_schema.py`
  lo valida.
- Si el tema requiere profundidad que no es de este vault, **enlaza al vault que toque**
  (relación entre vaults) en vez de duplicar el contenido.
