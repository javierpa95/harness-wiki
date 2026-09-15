---
name: create-vault
description: Use when adding a new domain vault to this Obsidian harness — full ritual: structure, contract, root registration, subagent, records. Triggers: crear vault, nuevo vault, añadir vault, alta de vault, create vault.
license: MIT
compatibility: opencode
metadata:
  author: "harness-know"
  version: "1.0"
---

# create-vault — ritual de alta de un vault nuevo

Un vault nuevo repite siempre las mismas decisiones. Saltarse una se paga después (un subagente
que no existe, una nota que no está dada de alta, un permiso demasiado abierto). Ejecuta el
ritual COMPLETO, en orden.

## Activation Contract

Úsala cuando haya que **crear un vault de dominio** en esta raíz: un ámbito de conocimiento
nuevo con su carpeta, su contrato y su subagente. NO para añadir una nota a un vault que ya
existe (eso es simplemente escribirlo donde toca).

## Hard Rules

- **Antes de crear nada, confirma con el humano**: nombre de carpeta y propósito. Una pregunta
  cada vez. Si no lo tiene claro, ayúdale a decidirlo — pero no lo inventes.
- **Verifica que no duplica** un vault existente: lee `index.md` de la raíz y comprueba que el
  propósito no encaja ya en otro.
- El `AGENTS.md` del vault **hereda** las reglas de la raíz y declara **solo lo que cambia**.
  Copiar el contrato raíz entero está prohibido: fabrica una segunda verdad que diverge.
- El subagente `vault-<slug>` **debe** llevar `edit` acotado a su carpeta y `task: deny`.
- Todo en español. Nunca secretos.

## Decision Gates

| Situación | Acción |
|---|---|
| El propósito ya lo cubre un vault existente | No crear; enruta ahí |
| Es un dominio nuevo | Sigue el ritual |
| Plantilla sin estrenar (`ejemplo/` existe) y es el primer vault del usuario | **Modo renombrar** (abajo) |
| El usuario no sabe dónde va algo concreto | No es un vault nuevo: es enrutamiento (Regla de oro) |

## Execution Steps

### Modo renombrar — primer uso de la plantilla

Si `ejemplo/` existe y el humano aún no tiene vaults, NO crees uno desde cero: **convierte el
ejemplo en su primer vault**. Las preguntas previas vienen del grilling (skill `harness-guide`
→ *Primer uso*: qué dominio, nombre, ¿trae notas o empieza de cero?). Después:

1. `mv ejemplo <nombre>` — renombra la carpeta ANTES de tocar nada más.
2. Grep de `ejemplo` en toda la raíz (`index.md`, `AGENTS.md`, `memory.md`, `.opencode/`,
   `<nombre>/`) y actualiza cada referencia viva (los logs append-only NO se reescriben: añade
   una línea nueva).
3. Renombra `.opencode/agents/vault-ejemplo.md` → `vault-<slug>.md` y ajusta su `description`,
   las variantes de `edit` y su cuerpo.
4. Ajusta los ficheros internos del vault (`AGENTS.md`, `index.md`, `log.md`): nombre nuevo y
   propósito real. La nota de muestra: bórrala o pídele al humano su primera nota de verdad.
5. Alta en la raíz (Paso 2) y entrada en `memory.md`.
6. **Reinicio de OpenCode** (tocaste `.opencode/`).

A partir del segundo vault, el ritual es el flujo normal de abajo.

### Paso 0 — Antes de crear nada

1. Lee `index.md` y `memory.md` de la raíz. Enumera los vaults existentes.
2. Pregunta (y espera respuesta): **nombre** de carpeta y **para qué** es el vault.
3. Comprueba que no duplica otro vault.

### Paso 1 — Estructura mínima

Crea dentro de `<nombre>/`:

```
<nombre>/
├── AGENTS.md     # contrato: qué es este vault + reglas propias (lo que cambia respecto a la raíz)
├── index.md      # catálogo: notas del vault, cómo se escribe aquí
└── log.md        # registro append-only (una línea por evento)
```

Reglas del `AGENTS.md` del vault:
- Declara arriba: "**Fuente canónica del vault.** Si hay contradicción, gana este fichero."
- **Menciona** lo innegociable heredado de la raíz; **no** lo copies en extenso.
- Añade SOLO las reglas que cambian respecto a la raíz. Escaso: un contrato desactualizado
  miente con autoridad.

### Paso 2 — Alta en la raíz (si no se hace, el vault no existe para los agentes)

1. `index.md` de la raíz:
   - Fila en la **tabla de vaults** (nombre, tipo, qué es, harness).
   - Extiende la frase-resumen.
   - Fila en la **Regla de oro** (si es… → va a…).
2. `memory.md` de la raíz:
   - Entrada `## [AAAA-MM-DD] harness | Nuevo vault: <nombre>/` con las decisiones (tipo, qué va,
     qué no va, git sí/no).
3. Actualiza el campo `updated:` del frontmatter de los ficheros que toques.

### Paso 3 — Subagente (obligatorio)

Crea `.opencode/agents/vault-<slug>.md` siguiendo el patrón de `vault-ejemplo.md`:

- `mode: subagent`, `description` que nombre el vault y su propósito en una línea.
- `permission.edit`: **`'*': 'deny'` + el scope con SUS TRES VARIANTES** — relativa
  (`'<carpeta>/**'`), con cualquier prefijo (`'**/<carpeta>/**'`) y con separador de Windows
  (`'**/<carpeta>\**'`). Sin las variantes, en Windows el `allow` no matchea y el subagente no
  puede escribir (ver skill `opencode-permissions`).
- `permission.task: 'deny'` — un subagente no re-orquesta.
- **Cuerpo fino (~15-20 líneas): arranca leyendo el `AGENTS.md`/`index.md` del vault ("su
  contrato manda sobre este prompt"), luego solo mandatos duros (acotación, registro,
  innegociables heredados) y a quién reportar lo transversal.**
  **NUNCA copies reglas del contrato al prompt.**
- Elige un color distinto a los agentes existentes.

Si el vault trae `.opencode/skills/` propios: **regístralos en `skills.paths` de
`.opencode/opencode.jsonc`** (los `.opencode/` anidados NO se autodescubren). Si trae
`commands/`: copia el comando a `.opencode/commands/` de la raíz como puntero.

Actualiza la tabla de agentes de `AGENTS.md` §5. Tras tocar `.opencode/`, **avisa de reiniciar
OpenCode** (no hay hot-reload).

### Paso 4 — Reporte final

Enumera: ficheros creados, ficheros de la raíz actualizados, pendientes, y recuérdale al humano
reiniciar OpenCode si tocaste `.opencode/`.

## Output Contract

Devuelve: rutas de los ficheros creados y editados + el nuevo subagente + si hay que reiniciar
OpenCode + ambigüedades sin resolver.

## References

- `.opencode/agents/vault-ejemplo.md` — el patrón de subagente a copiar.
- `AGENTS.md` (raíz) → §5 Agentes y §7 Añadir un vault.
- Skill `harness-config` — si el vault toca la config (skills anidadas, permisos).
- Skill `opencode-permissions` — las variantes de rutas en Windows.
