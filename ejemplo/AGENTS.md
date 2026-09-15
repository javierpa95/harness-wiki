---
updated: 2026-09-15
tags: [vault, ejemplo]
---
# AGENTS.md — contrato del vault `ejemplo/`

**Fuente canónica de este vault.** Si hay contradicción, gana este fichero.

> Este es el patrón a copiar cuando crees un vault con la skill `create-vault`. Un contrato de
> vault declara **solo lo que cambia respecto a la raíz**; lo demás se hereda, no se copia.

## Qué es este vault

Vault de **muestra**. Existe para que veas el patrón funcionando (contrato + catálogo + registro)
y para probar el enrutamiento (`/vault ejemplo <tarea>`). **Bórralo cuando tengas tus vaults.**

## Reglas propias (lo que cambia respecto a la raíz)

- Aquí vive el conocimiento del dominio `ejemplo`. Todo lo demás se hereda del contrato de la
  raíz (`AGENTS.md`).
- Idioma: español.
- Nada de secretos.
- El registro del vault es `log.md` (append-only, una línea por evento).

## Innegociables heredados de la raíz

- Nunca un secreto en un fichero.
- El conocimiento vive en su vault, no en la raíz.
- Los agentes no escriben ficheros vía shell: se editan con las herramientas del harness.
