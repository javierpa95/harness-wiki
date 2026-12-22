---
name: harness-config
description: "Trigger: agentes.json, sync_agentes, opencode.jsonc, permisos, trampa Windows, edit acotado, .agents, guard_pre_tool, CLAUDE.md, T3 Code, delegate_task, t3_thread_launch, MCP vaultgraph, configurar harness. Configuración técnica multi-harness (absorbe opencode-permissions)."
---

# harness-config — configuración técnica multi-harness

Manual operativo unificado para mantener la infraestructura de Harness-Wiki en **OpenCode**,
**Antigravity / T3 Code** y **Claude Code** (absorbe la antigua skill `opencode-permissions`).
En harnesses sin selector de agente primario, esta skill hace las veces del agente `harness-expert`.

---

## 0. Plugin de guarda de runtime (`obsidian-guard`)

`.opencode/plugins/obsidian-guard/` (`index.ts` + `guard.mjs`) es un plugin de servidor OpenCode
V2 que engancha `execute.before` y delega en `.agents/scripts/guard_pre_tool.py` (mismo motor
determinista que usa Antigravity / T3 Code). Si Python falla, `guard.mjs` aplica un fallback
TS fail-closed (secretos, escritura vía shell, `git init` / `push --force`). Se autodescubre:
no requiere entrada en `opencode.jsonc`. Si tu versión de OpenCode no lo carga, revísala o
desactívalo retirando la carpeta; los permisos duros de `opencode.jsonc` siguen vigentes.

---

## 1. Fuente única de roles y modelos (`agentes.json` + `sync_agentes.py`)

Los modelos **no** se fijan a mano en cada agente ni se versionan claves API:
- [`agentes.json`](../../../agentes.json) define los 5 roles (`orquestador`, `vault`, `ejecutor`,
  `auditor`, `harness`) con **`model: null` por defecto** (hereda el modelo por defecto del
  harness).
- Para asignar modelos: edita `agentes.json` y propaga con:
  ```bash
  python .opencode/scripts/sync_agentes.py --show
  python .opencode/scripts/sync_agentes.py --dry-run
  python .opencode/scripts/sync_agentes.py
  python .opencode/scripts/sync_agentes.py --check
  ```
- Las **claves API y credenciales de proveedor** viven siempre en la configuración global de tu
  harness (`~/.config/opencode/opencode.json`, etc.), jamás en este repositorio.

---

## 2. OpenCode (`.opencode/`) y permisos

### Reglas clave de OpenCode
- **Validación estricta:** `opencode.jsonc` debe respetar `https://opencode.ai/config.json`.
- **Recarga en OpenCode V2:** tras tocar `opencode.jsonc` o `.opencode/agents/*.md`, usa
  `/reload` (o `opencode reload`) y verifica con `opencode debug config`; si no entra, reinicia.
- **No uses `tools:`** (obsoleto desde v1.1.1; todo vive bajo `permission`).
- **`.opencode/` anidados en vaults no se autodescubren:** registra skills anidadas en
  `skills.paths` de `.opencode/opencode.jsonc`.
- **Agentes:** prompt en el body del `.md`; frontmatter permitido (`name`, `model`, `variant`,
  `description`, `mode`, `hidden`, `color`, `steps`, `options`, `permission`, `disable`,
  `temperature`, `top_p`). Los subagentes `vault-*` siempre **apuntan** al `<vault>/AGENTS.md`
  (nunca lo copian) y llevan `task: deny`.

### Permisos y la trampa de rutas en Windows
- Acciones posibles: `"allow"`, `"ask"`, `"deny"`.
- **Evaluación por patrón:** **la ÚLTIMA regla que coincide gana** → pon `'*': 'deny'` primero y
  los `'allow'` específicos después. Los permisos del agente priman sobre el config global.
- **Trampa de Windows:** en Windows, las herramientas `edit`/`write` reciben rutas absolutas con
  barra invertida (`C:\...\mi-vault\nota.md`), y OpenCode compara literal sin normalizar `\`.
  Si solo pones `'mi-vault/**'`, el subagente queda bloqueado o intenta escapar vía shell.
- **Solución obligatoria en todo `vault-<slug>.md`:** declara las **tres variantes**:
  ```yaml
  permission:
    edit:
      '*': 'deny'
      'mi-vault/**': 'allow'
      '**/mi-vault/**': 'allow'
      '**/mi-vault\**': 'allow'
    task: deny
  ```
- Nunca "arregles" un `edit` que falla abriendo `bash` para escribir ficheros.
- **Escape hatches** si OpenCode no arranca por config inválido:
  `OPENCODE_DISABLE_PROJECT_CONFIG=1`, `OPENCODE_DISABLE_DEFAULT_PLUGINS=1`, `OPENCODE_PURE=1`.
- **MCP local `vaultgraph` en OpenCode:** está comentado en `.opencode/opencode.jsonc`; descomenta
  el bloque `"mcp"` para activarlo (6 verbos locales, solo stdlib). También se prueba desde CLI:
  `python .opencode/mcp/vaultgraph.py --call estado` (o `--call buscar --param query=tema`).

---

## 3. Antigravity / T3 Code (`.agents/`, hooks y MCP)

Estructura del puente nativo en `.agents/`:
- `.agents/rules/obsidian-bootstrap.md` — regla de arranque (remite a `AGENTS.md` §2).
- `.agents/rules/t3-orquestacion.md` — operativa opcional de T3 Code con varios hilos
  (`freshContext`, `[COMPACTABLE]`, subhilos efímeros, escritor único por fichero).
- `.agents/skills.json` — índice de las skills de `.opencode/skills/`.
- `.agents/plugins/obsidian-vault/{plugin.json, hooks.json, mcp_config.json}` — plugin local.
- `.agents/scripts/run_mcp.py` — lanzador portable de `.opencode/mcp/vaultgraph.py` (6 verbos:
  `estado`, `huecos`, `impacto`, `deuda`, `esquema`, `buscar`).
- `.agents/scripts/guard_pre_tool.py` — barrera determinista `PreToolUse`:
  - **`deny`:** `.env*`, `_claves/`, `credentials/`, `_private/`, `_local/`, `_no-sync/`, `*.key`, `*.pem`,
    escritura por shell (`>`, `Set-Content`, `Out-File`, `WriteAllText`, `tee`), `git init`
    dentro de vaults, `git push --force`/`-f`, y notas Markdown de vault con YAML v3.0 inválido
    (validado vía `_esquema.py`).
  - **`ask`:** comandos destructivos de borrado (`rm`, `del`, `Remove-Item`, `rmdir`).

### Trabajo con hilos y worktrees en T3 Code
- **`delegate_task`:** úsalo para delegar una subtarea concreta, invocar otro proveedor/modelo o
  aislar cambios en un worktree separado (`isolation: "worktree"`).
- **`t3_thread_launch` / `create_threads`:** úsalos **solo** cuando el usuario pida explícitamente
  abrir un nuevo hilo independiente de nivel superior (nunca para sustituir una subtarea).
- Nunca crees worktrees a mano por shell para suplantar el ciclo de vida de delegación de T3 Code.

---

## 4. Claude Code (`CLAUDE.md`)

- [`CLAUDE.md`](../../../CLAUDE.md) es una **copia mínima real (no symlink)** para funcionar sin
  privilegios extra en Windows y worktrees.
- Si algo contradice a `AGENTS.md`, **gana `AGENTS.md`**. Al cambiar reglas estructurales en
  `AGENTS.md`, actualiza `CLAUDE.md` en el mismo commit manteniendo su brevedad.

---

## Checklist tras cualquier cambio técnico

1. `python .opencode/scripts/sync_agentes.py --check`
2. `python .opencode/scripts/check_sistema.py`
3. `python -m unittest discover -s .opencode/scripts/tests -v`
4. Si tocaste `.opencode/`, recuerda al usuario usar `/reload` en OpenCode V2 (o reiniciar si no entra).
