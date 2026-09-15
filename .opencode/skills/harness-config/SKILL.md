---
name: harness-config
description: Use when editing or creating OpenCode configuration in this project — opencode.jsonc, MCP servers, permission rules, agents, skills, commands. Also when adding a vault subagent, registering nested skills, or troubleshooting config load order. Do NOT use for the content of the vaults themselves.
---

# harness-config — tocar la configuración del harness

Guía para tocar con seguridad la infraestructura de agentes de esta raíz (`.opencode/`). Cada
cambio aquí afecta a todos los flujos.

> Fuente autorizada: `https://opencode.ai/config.json` (schema) y `https://opencode.ai/docs/`.
> Si un campo no está cubierto aquí, **consulta el schema antes de adivinar**: un campo mal deja
> el config inválido y OpenCode no arranca.

## Reglas de oro

1. **El config se valida estricto**: OpenCode rechaza un `opencode.jsonc` inválido y no arranca.
   Valida contra `https://opencode.ai/config.json` antes de asumir que un campo existe.
2. **No hay hot-reload**: el config se carga al arrancar. Tras cualquier cambio, **avisa al
   usuario de reiniciar OpenCode**.
3. **Fusión (merge) de configs**, no reemplazo. Orden de precedencia (lo último sobrescribe):
   remote → global (`~/.config/opencode/opencode.json`) → custom (`OPENCODE_CONFIG`) → proyecto
   (`.opencode/opencode.jsonc`) → `.opencode/` (agent/command/plugin) → inline
   (`OPENCODE_CONFIG_CONTENT`).
4. **No uses `tools:`** en agentes: deprecado desde v1.1.1, fusionado en `permission`.
5. **Los `.opencode/` anidados NO se autodescubren**: OpenCode solo escanea el proyecto y el
   global. Para exponer una skill de un vault, regístrala en `skills.paths` del
   `.opencode/opencode.jsonc` o copia el comando a la raíz.

## Permisos

Cada regla resuelve a `"allow"`, `"ask"` o `"deny"`.

- Claves: `read, edit (cubre write/edit/patch), glob, grep, list, bash, task, skill, lsp,
  question, webfetch, websearch, external_directory, doom_loop, todowrite`.
- `read, edit, glob, grep, list, bash, task, external_directory, lsp, skill`: acción u **objeto
  por patrón**.
- `question, webfetch, websearch, doom_loop, todowrite`: solo acción plana.
- **Objeto por patrón: la ÚLTIMA que matchea gana.** Pon `"*"` al inicio y lo específico después.
- **Los permisos de agente PRIMAN sobre el config global.**
- Detalle y trampas (Windows): skill `opencode-permissions`.

```json
"permission": {
  "edit": { "*": "deny", "mi-vault/**": "allow" },
  "bash": { "*": "ask", "git status*": "allow" }
}
```

## `task` — quién puede lanzar a quién

`permission.task` controla qué subagentes puede lanzar un agente vía Task (globs, última regla
gana).

Política de esta raíz:

- `obsidian` (primario): `task: allow` — orquesta los `vault-*` y lanza `harness-auditor` y
  `vault-crear`.
- `vault-*` (subagentes): `task: deny` — un subagente no re-orquesta. Si una tarea necesita dos
  vaults, el orquestador lanza dos en paralelo y cruza él.
- El usuario siempre puede `@vault-x` a mano, aunque el permiso lo niegue al modelo.

## MCP servers

En `.opencode/opencode.jsonc` bajo `mcp`, objeto por nombre, discriminado por `type`:

```json
"mcp": {
  "context7": { "type": "remote", "url": "https://mcp.context7.com/mcp", "enabled": true },
  "engram": { "type": "local", "command": ["engram", "mcp", "--tools=agent"], "enabled": true }
}
```

- `type` es `"local"` (con `command`, array de strings) o `"remote"` (con `url` y `headers`
  opcional).
- Prefiere **nombre de binario portable** sobre rutas absolutas — el config puede viajar entre
  dispositivos.
- Para desactivar un server heredado del global: `"nombre": { "enabled": false }`.

## Archivo de agente

`.opencode/agents/<name>.md`: frontmatter + body (el body es el `prompt`).

Campos válidos: `name, model, variant, description, mode, hidden, color, steps, options,
permission, disable, temperature, top_p`. Otros se rutean a `options`.

- `mode`: `primary` (Tab), `subagent` (vía Task o `@`), `all`.
- Un subagente hereda el modelo del primario salvo `model:` explícito.
- Regla de oro: el prompt de un subagente **apunta** al `AGENTS.md` del vault ("léelo y
  obedece"), **nunca lo copia**.

## Skills

El loader escanea `**/SKILL.md` dentro de los directorios de skills: `.opencode/skills/` de la
raíz, el global, y las rutas de `skills.paths`. La carpeta se llama como la skill; el archivo es
`SKILL.md` exacto.

```markdown
---
name: mi-skill
description: One sentence with what it does AND when to trigger. Front-load keywords.
---
(cuerpo)
```

- `name` obligatorio, minúsculas con guiones, ≤64 chars, **coincide con el nombre de carpeta**.
- `description` efectivamente obligatorio: sin él la skill se filtra y el modelo nunca la ve.
- **Nombres duplicados**: si la misma skill existe en dos rutas, gana la de proyecto (raíz).

## Commands

En `.opencode/commands/<name>.md`. `$ARGUMENTS` se reemplaza con lo que el usuario escriba;
`$1`, `$2` son posicionales. **Solo se descubren los de la raíz y el global.**

## Checklist antes de terminar

- [ ] ¿Validé el JSON/JSONC contra el schema?
- [ ] ¿El agente/skill tiene frontmatter válido (`description`, `mode`, `permission`)?
- [ ] ¿El subagente nuevo tiene su `edit` acotado (con las variantes de Windows) y `task: deny`?
- [ ] ¿Documenté el cambio en `AGENTS.md` §5 y en `index.md`?
- [ ] ¿Avisé al usuario de reiniciar OpenCode?
