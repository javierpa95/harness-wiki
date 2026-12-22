---
title: Una nota de muestra
tipo: zettel
created: 2026-09-19
updated: 2026-12-22
madurez: perenne
tags:
  - ejemplo
  - muestra
---
# Una nota de muestra

Esta nota existe para que veas cómo se ve una nota del sistema con el esquema **YAML v3.0**.

## Wikilinks

Los enlaces internos se escriben con doble corchete: vuelve al [[index|catálogo del vault]].
Obsidian rastrea los renombrados automáticamente, y `find_broken.py` comprueba tanto wikilinks
como adjuntos y anclas `#sección`.

## Callouts

> [!tip] Un consejo
> Usa callouts para destacar información sin gritarla con negritas.

> [!warning] Un aviso
> Para algo que puede morder si lo ignoras.

## Propiedades (frontmatter v3.0)

Arriba, entre `---`, van las propiedades: `title`, `tipo`, `created`, `updated`, `madurez`,
`tags`… Son buscables y filtrables desde Obsidian.

- **Valores cerrados:** `tipo` y `madurez` (y `estado` únicamente en `tarea` o `proyecto`) se
  leen de `config.json` (raíz) y se validan de forma determinista con `check_schema.py` o
  `nota.py`.
- **Tú no tienes que memorizar el esquema:** dile al agente en lenguaje natural (*"guarda esto"*)
  y él crea la nota con YAML válido y la valida antes de terminar.

## Para qué sirve esto

Cuando digas **`/start`** o **"quiero empezar"**, el onboarding renombrará `ejemplo/` a tu primer vault real.
Más detalles en la skill `onboarding-profesor`.
