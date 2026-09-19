---
title: Una nota de muestra
tipo: zettel
estado: permanente
updated: 2026-09-19
tags:
  - ejemplo
  - muestra
---
# Una nota de muestra

Esta nota existe para que veas cómo se ve una nota del sistema.

## Wikilinks

Los enlaces internos se escriben con doble corchete: vuelve al [[index|catálogo del vault]].
Obsidian rastrea los renombrados automáticamente, así que los wikilinks no se rompen si mueves
la nota (y `find_broken.py` detecta los que se rompen de verdad).

## Callouts

> [!tip] Un consejo
> Usa callouts para destacar información sin gritarla con negritas.

> [!warning] Un aviso
> Para algo que puede morder si lo ignoras.

## Propiedades (frontmatter)

Arriba, entre `---`, van las propiedades: `title`, `tipo`, `estado`, `updated`, `tags`… Son
buscables y filtrables desde Obsidian.

**Los valores no se improvisan**: `tipo` y `estado` solo admiten los valores cerrados de
`config.json` (en la raíz). Tú no tienes que saberlo — díselo al agente en lenguaje natural
("guarda esto") y él escribe el YAML correcto y lo valida con el script `check_schema.py`.

## Para qué sirve esto

Cuando crees tu primer vault real, **borra este** y usa su estructura como modelo. Más detalles
en la skill `harness-guide`.
