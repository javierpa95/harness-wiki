# Temario del onboarding

## Las 4 etapas y los 8 hitos esenciales

| Etapa | Hitos | Qué aprende |
|---|---|---|
| 1 · Despegue | 1–2 | Qué es el sistema multi-harness y su primer vault real |
| 2 · Bucle diario | 3–4 | Capturar, enfocar y convertir en conocimiento YAML v3.0 |
| 3 · Confianza y orden | 5–6 | Memoria en dos bloques, foco/deuda y control determinista |
| 4 · Autonomía | 7–8 | Crecer con orden y personalizar el sistema |

## Hitos

### 1. Mapa mental: la raíz enruta, los vaults guardan

- **Explicar:** raíz = recepción y catálogo (`index.md`, `AGENTS.md`, `CLAUDE.md`,
  `CAPTURA.md`, `CONTEXTO_ACTIVO.md`, `TODO.md`, `memory.md`); vault = carpeta de dominio con
  sus 4 ficheros base (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`). El mismo contrato sirve en
  OpenCode (`.opencode/`), Antigravity / T3 Code (`.agents/`) y Claude Code (`CLAUDE.md`).
- **Práctica:** pide que diga en una frase dónde guardaría algo de su trabajo y refuérzale la
  Regla de oro de `index.md`.
- **Superado si:** responde correctamente y entiende que la raíz no guarda conocimiento.

### 2. Primer vault real creado desde `ejemplo/`

- **Explicar:** `ejemplo/` es una plantilla viva; `agentes.json` define 5 roles con
  `model: null` por defecto (sin atarte a ningún proveedor). Al renombrar `ejemplo/` se
  actualizan carpeta, índice, `config.json`, subagente `vault-<slug>` y `TODO.md`.
- **Práctica:** sigue `references/guion-arranque.md` (opcionalmente revisa `agentes.json` +
  `sync_agentes.py`) y renombra `ejemplo/` delegando en `create-vault`.
- **Superado si:** existe un vault real con `AGENTS.md`, `index.md`, `log.md`, `TODO.md` y
  subagente `vault-<slug>.md` con `edit` acotado y `task: deny`.

### 3. Bandeja única `CAPTURA.md` y foco `CONTEXTO_ACTIVO.md`

- **Explicar:** todo lo suelto entra en `CAPTURA.md` (solo la usa el humano; los agentes nunca
  vuelcan deuda ahí). El foco inmediato (máx. 3 casillas) vive en `CONTEXTO_ACTIVO.md` y las
  tareas trazables en `TODO.md`.
- **Práctica:** pide que escriba una idea real en `CAPTURA.md` y diga *"ordena la captura"*.
  Enrútala con `harness-proactive`/delegación y tacha lo procesado con fecha y destino.
- **Superado si:** la captura quedó tachada y la idea vive en su sitio (o en `TODO.md` si era
  una tarea).

### 4. Primera nota bien hecha (YAML v3.0 + wikilinks + índice)

- **Explicar:** frontmatter v3.0 con valores cerrados de `config.json` (`tipo` y `created`
  obligatorios; `madurez` en `zettel`; `estado` solo en `tarea`/`proyecto`). Se crea con
  `nota.py crear` (o edición directa), se enlaza con `[[wikilink]]` y se da de alta en el
  `index.md` y `log.md` del vault.
- **Práctica:** cread juntos una nota real de su dominio, enlazadla a otra existente y
  añadidla al índice.
- **Superado si:** `python -B .opencode/scripts/check_schema.py --vault <slug>` termina en 0 y
  la nota está en el índice.

### 5. Memoria transversal (`memory.md`, `TODO.md` y `relaciones.md`)

- **Explicar:** `memory.md` tiene dos bloques — `## Decisiones vigentes` (foto actual editable)
  y `## Registro` (append-only: `- [YYYY-MM-DD] tipo | resumen`, rotado con `memoria.py`). Solo
  lo escribe el orquestador. `relaciones.md` recoge conexiones entre vaults; `TODO.md` controla
  la deuda con caducidad de 120 días (`todo.py --check`).
- **Práctica:** pide una decisión o acuerdo de trabajo que quiera fijar y regístralo en ambos
  bloques de `memory.md`.
- **Superado si:** entiende qué va a `memory.md` vs `TODO.md` vs `CAPTURA.md` y hay una entrada
  real.

### 6. Control determinista (`gate.py`, `check_sistema.py` y `/audita`)

- **Explicar:** lo mecánico lo valida un script en Python stdlib, no la improvisación.
  `gate.py` ejecuta de un golpe `check_sistema.py` (8 categorías), `check_agents.py`,
  `sync_agentes.py --check`, `find_broken.py` y la suite `unittest`. También están
  `guard_diff.py` (control de alcance) y las guardas de runtime (`obsidian-guard` /
  `guard_pre_tool.py`).
- **Práctica:** ejecutad juntos `python -B .opencode/scripts/gate.py` y leed la salida. Si algo
  falla, corregidlo antes de seguir.
- **Superado si:** el gate pasa en verde (`GATE: OK · 5/5`) y sabe dónde vive el inventario de
  scripts (`.opencode/scripts/README.md`).

### 7. Crecer con orden (`/vault crear` y permisos acotados)

- **Explicar:** cuándo crear otro vault (un dominio con reglas propias) vs una nota más; cada
  `vault-*` apunta a su `<vault>/AGENTS.md`, tiene `edit` acotado (3 variantes POSIX/Windows) y
  `task: deny`; el orquestador cruza vaults en paralelo.
- **Práctica:** dile que imagine un posible segundo vault (sin crearlo todavía) y decidid
  juntos si merece carpeta propia o cabe en su vault actual / `CAPTURA.md`.
- **Superado si:** justifica la decisión con criterios (dominio propio, tamaño, reglas
  distintas) y conoce `/vault crear <nombre> <para qué>`.

### 8. Personalizar el sistema (`config.json`, `agentes.json` y skills)

- **Explicar:** los valores cerrados del YAML viven en `config.json` (perfiles por vault); los
  modelos en `agentes.json` (+ `sync_agentes.py`); los flujos repetidos se capturan como skill
  con `create-skills` y se catalogan en `CATALOGO.md` y `.agents/skills.json`.
- **Práctica:** propón un ajuste pequeño y real (por ejemplo, añadir un tipo o perfil en
  `config.json`, asignar un rol en `agentes.json` o esbozar una skill para un flujo repetido),
  aplícalo con él y ejecuta `gate.py`.
- **Superado si:** el cambio quedó aplicado, documentado y el gate sigue en verde.

## Opcionales (cuando te apetezca)

- Búsqueda local FTS5 y grafo: `python -B .opencode/scripts/buscar.py "consulta"` y MCP
  `vaultgraph` (6 verbos: `estado`, `huecos`, `impacto`, `deuda`, `esquema`, `buscar`).
- Obsidian CLI (`obsidian help`).
- Método Zettelkasten / BASB: skill `zettelkasten`.
- Commits atómicos y cierre de sesión (Git opcional): skill `git-vault` + `cierre_sesion.py`.

## Formato de `.opencode/progreso-aprendizaje.md`

```markdown
# Progreso de aprendizaje

- Nivel elegido: cero | intermedio | técnico
- Iniciado: YYYY-MM-DD
- Última sesión: YYYY-MM-DD

## Esenciales (3/8)
- [x] 1. Mapa mental: la raíz enruta, los vaults guardan (YYYY-MM-DD)
- [x] 2. Primer vault real creado desde ejemplo/ (YYYY-MM-DD)
- [x] 3. Bandeja única CAPTURA.md y foco CONTEXTO_ACTIVO.md (YYYY-MM-DD)
- [ ] 4. Primera nota bien hecha (YAML v3.0 + wikilinks + índice)
- [ ] 5. Memoria transversal (memory.md, TODO.md y relaciones.md)
- [ ] 6. Control determinista (gate.py, check_sistema.py y /audita)
- [ ] 7. Crecer con orden (/vault crear y permisos acotados)
- [ ] 8. Personalizar el sistema (config.json, agentes.json y skills)

## Opcionales (cuando te apetezca)
- [ ] Búsqueda FTS5 y MCP vaultgraph
- [ ] Obsidian CLI
- [ ] Zettelkasten (skill zettelkasten)
- [ ] Commits y cierre de sesión (skill git-vault)
```

## Inferir progreso si el fichero no existe

- Existe un vault distinto de `ejemplo/` con `AGENTS.md` → hito 2 probable.
- Ese vault tiene notas de contenido además de `index.md` → hito 4 probable.
- `memory.md` tiene entradas reales en `## Registro` (no solo la plantilla) → hito 5 probable.
- `gate.py` pasa → hito 6 probable.
Sugiere el progreso inferido, pide confirmación y continúa por el primer `[ ]`.
