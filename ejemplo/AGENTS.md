---
updated: 2026-12-14
tags: [vault, ejemplo]
---
# AGENTS.md — contrato del vault `ejemplo/`

**Fuente canónica de este vault.** Si hay contradicción con la raíz, gana este fichero.

> Este es el patrón que replica la skill `create-vault`. Un contrato de vault declara **solo lo
> que cambia respecto a la raíz**; lo demás se hereda, no se copia.

## Qué es este vault

Vault de **arranque**. Muestra el patrón base completo (`AGENTS.md` + `index.md` + `log.md` +
`TODO.md`) y sirve para probar el enrutamiento (`/vault ejemplo <tarea>`). Durante el onboarding
(*"quiero empezar"*), el agente lo **renombra** a tu primer vault real.

## Reglas propias (lo que cambia respecto a la raíz)

- Aquí vive el conocimiento del dominio `ejemplo`. El resto de reglas se heredan del contrato de
  la raíz (`AGENTS.md`).
- Registro de actividad del vault: [`log.md`](log.md) (append-only).
- Tareas y deuda propias del vault: [`TODO.md`](TODO.md) (con fecha `[YYYY-MM-DD]`).
- Esquema YAML: perfil `comun` en `config.json` v3.0 (`tipo` + `created` obligatorios en notas
  nuevas; `madurez` para conocimiento; `estado` solo para `tarea`, `proyecto` o `protocolo`).

## Innegociables heredados de la raíz

- Idioma: español (salvo que tu fork defina otro).
- Nunca un secreto en un fichero versionado.
- El conocimiento vive en su vault, no en la raíz.
- Nunca escribir ficheros vía shell ni editar en paralelo el mismo archivo.
