---
name: create-vault
description: "Trigger: crear vault, nuevo vault, añadir vault, renombrar ejemplo, alta de vault. Ritual v2 completo: estructura de 4 ficheros (con TODO.md), config.json v3.0, subagente acotado POSIX/Windows y validación."
license: MIT
compatibility: opencode, antigravity, claude-code
metadata:
  author: "harness-wiki"
  version: "2.0"
---

# create-vault — ritual v2 de alta (o renombrado) de un vault

Ejecuta el ritual **completo y en orden** para crear un vault nuevo o convertir `ejemplo/` en el
primer vault real durante el onboarding.

## Hard Rules

1. **Confirma antes de crear:** nombre de carpeta (slug limpio en minúsculas) y propósito (una
   pregunta cada vez). Verifica en `index.md` que no duplica un vault existente.
2. **Estructura mínima v2 (4 ficheros):** todo vault lleva `AGENTS.md`, `index.md`, `log.md` y
   `TODO.md`.
3. **Herencia sin copia:** `<vault>/AGENTS.md` declara **solo lo que cambia** respecto al
   `AGENTS.md` de la raíz.
4. **Subagente acotado:** `.opencode/agents/vault-<slug>.md` debe llevar `permission.edit` con
   `'*': 'deny'` y las **3 variantes POSIX/Windows** (`'<slug>/**'`, `'**/<slug>/**'`,
   `'**/<slug>\**'`) más `task: deny`.
5. **Esquema v3.0:** registra el vault en `config.json -> vaults` (perfil `"comun"` por defecto).

---

## Modo renombrar (primer uso, cuando `ejemplo/` aún existe)

Si el humano aún no tiene vaults reales, **convierte `ejemplo/`** en su primer vault:
1. Renombra `ejemplo/` → `<slug>/` (`git mv` si hay Git, o mover carpeta).
2. Actualiza las referencias vivas:
   - `config.json` (`"vaults": { "<slug>": "comun" }`)
   - `index.md` raíz (tabla de vaults y textos de referencia)
   - `<slug>/AGENTS.md`, `<slug>/index.md`, `<slug>/TODO.md`
   - En `<slug>/log.md`: añade arriba una nueva entrada `## [YYYY-MM-DD] vault | Renombrado desde ejemplo/` sin borrar el historial previo.
3. Renombra `.opencode/agents/vault-ejemplo.md` → `.opencode/agents/vault-<slug>.md` y sustituye
   `ejemplo` por `<slug>` en `description`, las 3 variantes de `permission.edit` y el cuerpo.
4. Ejecuta las validaciones del Paso 5.

---

## Flujo normal (crear un segundo vault o posterior)

### Paso 1 — Crear la estructura de 4 ficheros en `<slug>/`

```text
<slug>/
├── AGENTS.md   # contrato local (solo lo que cambia respecto a la raíz; con updated: YYYY-MM-DD)
├── index.md    # catálogo del vault
├── log.md      # registro append-only con la entrada de nacimiento
└── TODO.md     # tareas y deuda propias del dominio (formato - [ ] [YYYY-MM-DD] ...)
```

### Paso 2 — Alta en la raíz y `config.json` v3.0

1. **`config.json`:** añade `"<slug>": "comun"` en `"vaults"` (o un perfil propio si lo requiere).
2. **`index.md` (raíz):** añade fila en `## Los vaults` y, si aplica, ajusta la Regla de oro.
3. **`memory.md` (raíz):** añade una línea `- [YYYY-MM-DD] harness | Nuevo vault \`<slug>/\`: <propósito>.`
   en `## Registro` (y refleja en `## Decisiones vigentes` si fija una frontera nueva).

### Paso 3 — Crear subagente `.opencode/agents/vault-<slug>.md`

Copia el patrón fino (~25 líneas) de `vault-ejemplo.md`:
- `mode: subagent`, `task: deny`, `edit` acotado con las 3 variantes POSIX/Windows.
- El cuerpo apunta a `<slug>/AGENTS.md` y `<slug>/index.md`, recuerda YAML v3.0, actualizar
  `log.md`/`index.md`/`TODO.md` y nunca escribir en `memory.md` ni `CAPTURA.md`.
- No pongas `model:` a mano: lo gestiona `agentes.json` + `sync_agentes.py`.

### Paso 4 — Propagar modelo (si `agentes.json` tiene rol `vault` configurado)

```bash
python .opencode/scripts/sync_agentes.py
```

### Paso 5 — Validación obligatoria antes de entregar

```bash
python .opencode/scripts/sync_agentes.py --check
python .opencode/scripts/check_agents.py --vault <slug>
python .opencode/scripts/check_schema.py --vault <slug>
python .opencode/scripts/check_sistema.py
```

Avisa al usuario de **reiniciar OpenCode** tras crear o renombrar agentes.
