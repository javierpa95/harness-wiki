---
name: opencode-permissions
description: Use when configuring or debugging OpenCode agent permissions — allow/ask/deny, per-pattern rules, scoping a subagent to a folder, or when an agent cannot write despite an allow rule. Triggers: permisos, permission, allow, deny, ask, edit acotado, no puede escribir.
---

# opencode-permissions — permisos en OpenCode

Controlan qué acciones requieren aprobación. Desde v1.1.1 la config booleana antigua `tools` está
obsoleta y se fusionó en `permission` (se acepta por compatibilidad).

## Acciones

Cada regla resuelve a una de:

- `"allow"` — ejecuta sin aprobación.
- `"ask"` — pide aprobación (opciones: *once* / *always* / *reject*).
- `"deny"` — bloquea.

## Reglas granulares (objeto)

La mayoría de permisos aceptan un objeto por patrón. Ejemplo:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "permission": {
    "bash": {
      "*": "ask",
      "git *": "allow",
      "rm *": "deny",
      "grep *": "allow"
    },
    "edit": {
      "*": "deny",
      "mi-vault/**": "allow"
    }
  }
}
```

**Las reglas se evalúan en orden y la ÚLTIMA que matchea gana.** Por eso: `"*"` primero, lo
específico después.

## Comodines

- `*` — cero o más caracteres.
- `?` — exactamente un carácter.
- Todo lo demás matchea literal.

`~` / `$HOME` al inicio de un patrón expanden el home (útil sobre todo en `external_directory`).

## Permisos disponibles

`read, edit (cubre write/edit/patch), glob, grep, bash, task, skill, lsp, webfetch, websearch,
external_directory, doom_loop, todowrite`.

Por defecto casi todo es `"allow"`; `doom_loop` y `external_directory` son `"ask"`. `.env` viene
denegado de fábrica en `read`.

## 🔴 Windows: la trampa del matching de rutas

> **Síntoma**: el agente dice "no puedo escribir, lo solucioné vía shell" y/o el usuario recibe
> muchas aprobaciones de bash. El `edit` no matchea, y el agente escribe por bash como parche.

**Causa raíz**: el matcher casa el patrón contra la ruta **tal cual llega al tool**:

1. En Windows el tool `write`/`edit` recibe rutas **ABSOLUTAS**
   (`C:\Users\tu-usuario\mi-cerebro\vault\nota.md`) — un patrón relativo (`'vault/**'`) NO
   matchea por el prefijo.
2. Las rutas llegan con **backslash** (`\`), y el patrón escrito con `/` matchea literal — los
   separadores no se normalizan.
3. Wildcards válidos: `*` (0+ chars), `?` (1 char). `**` equivale a `*` (no hay semántica de
   directorios estilo gitignore), pero `**/prefijo/...` SÍ aporta: casa el prefijo en cualquier
   posición de la ruta.

**Solución probada** — declara el scope con **todas** las variantes:

```yaml
permission:
  edit:
    '*': 'deny'
    'mi-vault/**': 'allow'            # relativa (POSIX/Linux)
    '**/mi-vault/**': 'allow'         # relativa con cualquier prefijo
    '**/mi-vault\**': 'allow'         # Windows, separador backslash
```

**No lo "arregles" relajando `bash`**: eso trata el síntoma (el agente escribe por shell porque
`edit` no matchea) y abre un agujero mayor.

**Los permisos no tienen hot-reload**: tras cambiarlos, **reinicia OpenCode** y verifica con una
escritura de prueba real del subagente afectado.

## Notas

- Las reglas de un agente **priman** sobre las globales (se fusionan).
- `external_directory` solo hace falta para rutas **fuera** del directorio de trabajo. Dentro del
  proyecto no aplica.
- Documentación oficial: `https://opencode.ai/docs/permissions/`.
