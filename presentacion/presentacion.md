# Harness-Wiki
### Tu segundo cerebro local, multi-harness y a prueba de agentes

Obsidian como interfaz · agentes de IA como equipo · Python como inspector

`github.com/javierpa95/harness-wiki` · v2

---

# El problema

- Capturas mucho, revisas poco: cientos de notas huérfanas y formatos inconsistentes.
- Cada agente inventa su YAML, sus rutas y sus reglas de memoria.
- Las decisiones importantes se pierden en el chat entre sesiones.
- El contexto de ayer no está en ninguna parte: o lo relees todo o planificas a ciegas.

---

# La idea en una frase

> **La raíz enruta y coordina. Los vaults guardan el conocimiento.**
> **Tú decides qué y por qué; los agentes ejecutan el cómo.**

- **Obsidian** es la interfaz humana (Markdown plano en tu disco).
- **Los agentes** son el equipo (OpenCode, Antigravity / T3 Code o Claude Code).
- **Python** es el inspector: scripts deterministas que validan, buscan y ordenan.
- **Local-first:** sin servidores, sin cuentas, sin nube. Licencia MIT.

---

# Filosofía: 5 principios

1. **El conocimiento vive en su vault**, nunca en la raíz. La raíz enruta.
2. **Una sola fuente de verdad:** contrato, valores cerrados y modelos no se duplican.
3. **Nunca un secreto en una nota:** punteros a dónde vive la credencial, jamás el valor.
4. **Cautela y control humano:** archiva antes de borrar; tú decides lo importante.
5. **Fronteras limpias:** `CAPTURA` es tuya, `TODO` es deuda, `CONTEXTO` es foco, `memory` son decisiones.

---

# Anatomía de la raíz

| Fichero | Para qué sirve |
|---|---|
| `AGENTS.md` | **Contrato canónico:** cómo se comportan los agentes |
| `index.md` | **Catálogo** y Regla de oro: dónde va cada cosa |
| `CONTEXTO_ACTIVO.md` | **Foco actual:** máx. 3 casillas + regla de congelación |
| `memory.md` | **Memoria:** Decisiones vigentes + Registro append-only |
| `TODO.md` | **Deuda y tareas** transversales (caducan >120 días) |
| `CAPTURA.md` | **Bandeja única del humano:** solo la escribes tú |
| `config.json` | **Esquema YAML v3.0** (valores cerrados, perfiles por vault) |
| `agentes.json` | **Fuente única** de roles y modelos (`model: null` por defecto) |

---

# Un vault = 4 ficheros

```text
mi-vault/
├── AGENTS.md   → contrato local: solo lo que cambia respecto a la raíz
├── index.md    → catálogo del vault (qué hay)
├── log.md      → registro append-only (qué pasó)
└── TODO.md     → tareas y deuda de ese dominio
```

- **Cada carpeta con `AGENTS.md` es un vault.** Aquí no hay carpetas de relleno.
- No pongas un `AGENTS.md` en cada subcarpeta: créalo solo si el agente debe
  comportarse **distinto** que en la carpeta padre.
- **Regla de profundidad:** gana siempre el contrato más cercano al trabajo.

---

# Contrato, catálogo, registro

- `AGENTS.md` dice **cómo** comportarse. Si otro fichero lo contradice, **gana él**.
- `index.md` dice **qué hay** y la Regla de oro de enrutamiento.
- `log.md` dice **qué pasó**. Nunca se reescribe el pasado: se añade una línea.
- El prompt de un subagente **apunta** al `AGENTS.md` de su vault; nunca lo copia.

> Un contrato desactualizado miente con autoridad y gana por profundidad.

---

# La Regla de oro: ¿dónde escribo cada cosa?

| Si es... | Va a... |
|---|---|
| Conocimiento de un **dominio concreto** | Su vault (`<vault>/`) |
| Una **relación** entre vaults | `relaciones.md` (solo orquestador) |
| Una **decisión transversal** | `memory.md` |
| El **foco inmediato** (1–3 frentes) | `CONTEXTO_ACTIVO.md` |
| Una **tarea/deuda** del harness · de un dominio | `TODO.md` raíz · `<vault>/TODO.md` |
| Una **captura rápida** del humano | `CAPTURA.md` |
| El **YAML de una nota** | `config.json` + `check_schema.py` / `nota.py` |
| Un **secreto** | **Nunca aquí.** Puntero, jamás el valor |

---

# Flujo diario en 4 movimientos

1. **Capturar:** todo lo suelto va a `CAPTURA.md`. Sin pensar dónde, sin formatear.
2. **"Ordena la captura":** el agente enruta cada ítem a su vault, a `TODO.md` o a `memory.md`.
3. **Enfocar:** 1–3 frentes en `CONTEXTO_ACTIVO.md`. Para abrir el cuarto, congela uno.
4. **Cerrar:** `cierre_sesion.py` valida y propone commits atómicos. Si hubo decisión
   transversal, se registra en `memory.md`.

> Los agentes nunca ensucian `CAPTURA.md` con su deuda técnica.

---

# Memoria que sobrevive

`memory.md` tiene dos bloques con reglas opuestas:

- **Decisiones vigentes** — editable y limpio: la foto actual.
- **Registro** — estrictamente append-only:
  `- [YYYY-MM-DD] tipo | resumen`
  (`decision`, `acuerdo`, `harness`, `aprendizaje`, `pendiente`, `resuelto`)

- Solo lo escribe el **orquestador**; los subagentes `vault-*` nunca lo tocan.
- Si crece, `memoria.py rotar` archiva lo antiguo **sin borrar nada**.

> Si no está en Markdown, no ha pasado.

---

# Carga condicional del contexto (AGENTS.md §2)

**No leas todo el repositorio por defecto.**

| Petición | Qué lees | Qué no cargas |
|---|---|---|
| Consulta puntual | `index.md` raíz + `index.md` del vault (o `buscar.py` / `vaultgraph`) | `memory.md`, `TODO.md`, otros vaults |
| Retomar sesión | `index.md` + `CONTEXTO_ACTIVO.md` + `Decisiones vigentes` | Historial completo de memoria |
| Editar notas | `<vault>/AGENTS.md` + `index.md` + bloque de `config.json` | Otros vaults |
| Ordenar captura | `CAPTURA.md` + Regla de oro | Notas no implicadas |
| Decisión transversal | `memory.md` + `rules/memoria.md` + `harness-config` | Notas de dominio |
| Auditoría | `check_sistema.py`, `check_agents.py`, `check_schema.py`, `sync_agentes.py` | Revisión manual antes del diagnóstico |

---

# Motor determinista (I): esquema y salud

Lo repetible **no se hace a ojo**. Python 3.10+ y **solo biblioteca estándar**.

| Pieza | Para qué |
|---|---|
| `gate.py` | Gate único: sistema, agentes, sync, enlaces y tests (`--rapido`, `--vault`, `--json`) |
| `guard_diff.py` | Control de alcance de cambios y zonas rojas para lotes autónomos |
| `_esquema.py` + `nota.py` | Motor YAML v3.0: crear, validar y normalizar notas |
| `check_schema.py` | Valida frontmatter contra `config.json` (con `--ratchet`) |
| `check_sistema.py` | Diagnóstico integral en 8 categorías universales |
| `check_agents.py` | Integridad de contratos, índices y registros raíz + vaults |
| `find_broken.py` | Enlaces rotos: wikilinks, adjuntos, anclas, Windows/POSIX |

---

# Motor determinista (II): buscar, memoria y cierre

| Pieza | Para qué |
|---|---|
| `buscar.py` | Búsqueda FTS5 + grafo de wikilinks: consulta, grafo, huecos, reindexado |
| `vaultgraph.py` | Servidor MCP local con 6 verbos: estado, huecos, impacto, deuda, esquema, buscar |
| `memoria.py` | Resumen de vigentes, cola del Registro y rotación a archivo |
| `todo.py` | Tareas con fecha: añadir, completar, caducar a >120 días |
| `sync_agentes.py` | Propaga modelos desde `agentes.json` a los agentes y detecta deriva |
| `cierre_sesion.py` | Validadores rápidos y propuesta de commits atómicos (Git opcional) |

---

# Multi-harness: un contrato, tres puertas

| Harness | Entrada | Guardrails |
|---|---|---|
| **OpenCode** | `.opencode/` (agentes, comandos, skills) | Permisos duros + plugin `obsidian-guard` |
| **Antigravity / T3 Code** | `.agents/` (reglas, skills, plugin, MCP) | `guard_pre_tool.py` determinista |
| **Claude Code** | `CLAUDE.md` (puntero mínimo) | Contrato canónico + skill `harness-config` |

- **`agentes.json` es la fuente única:** 5 roles (`orquestador`, `vault`, `ejecutor`,
  `auditor`, `harness`) con **`model: null`** por defecto.
- Rellenas tus modelos una vez y `sync_agentes.py` los propaga.
- Las claves API viven en la configuración global de tu harness, **nunca en el repo**.

---

# Agentes: quién hace qué

```text
obsidian (orquestador)
   ├── @vault-<tema>   → solo escribe en su carpeta · task: deny
   ├── harness-expert  → configuración técnica multi-harness
   ├── vault-crear     → ritual de alta o renombrado de un vault
   └── harness-auditor → solo lectura: contratos vs. disco
```

- El orquestador **enruta y delega**; no escribe notas de dominio.
- Cada `vault-*` lee su `<vault>/AGENTS.md` y tiene `edit` acotado a su carpeta.
- Un subagente **no re-orquesta** (`task: deny`). Si falla dos veces, el orquestador lo hace.
- Lo transversal (`memory.md`, `CONTEXTO_ACTIVO.md`, `TODO.md` raíz, `relaciones.md`)
  lo escribe **solo** el orquestador.

---

# Skills principales

| Skill | Cuándo se carga |
|---|---|
| `onboarding-profesor` | `/start`: profesor paso a paso (4 etapas, 8 hitos, checklist y dudas puntuales) |
| `harness-sistema` | Mapa vivo en 4 capas, repo oficial, issues y mejora continua |
| `create-vault` | Crear o renombrar un vault (ritual completo) |
| `harness-memory` | Ritual de los dos bloques y rotación de memoria |
| `harness-proactive` | "Guarda esto", "no sé dónde va": flujo completo y cero jerga |
| `harness-config` | Configuración técnica multi-harness (agentes.json, permisos, .agents, T3) |
| `git-vault` | Commits atómicos y cierre de sesión |
| `llm-wiki` · `zettelkasten` | Filosofía del wiki y método opcional de notas |
| `degradar-concepto` | Baja un concepto atascado al suelo con ejemplos del propio vault y lo destila a nota atómica |
| `obsidian-*` · `defuddle` | Sintaxis, bases, canvas, extracción de webs |

Catálogo completo en `.opencode/skills/CATALOGO.md`

---

# Guardas y seguridad

- **Cero secretos:** `.env*`, `_claves/`, `credentials/`, `_private/`, `_local/`, `_no-sync/`,
  `*.key`, `*.pem` bloqueados en lectura y escritura.
- **Nunca escribir ficheros por shell** (`>`, `Set-Content`, `Out-File`, `tee`):
  siempre las herramientas de edición del harness.
- **Git con freno:** `git init` dentro de un vault y `push --force` están prohibidos.
- **Borrar = confirmar:** `rm`, `del`, `Remove-Item` piden confirmación; archiva antes de borrar.
- **Guardas deterministas:** `guard_pre_tool.py` + plugin `obsidian-guard` con
  fallback fail-closed; prioridad de permisos por agente.
- **Local-first:** Markdown y JSON en tu disco. Sin nube ni cuentas. Licencia MIT.

---

# Qué trae la v2 (y lo que viene)

**En esta versión (v2):**

- Contrato con carga condicional, foco, deuda y memoria en dos bloques
- Esquema YAML v3.0 + motor determinista (`gate.py`, `guard_diff.py`) + suite `unittest`
- Búsqueda FTS5 + grafo (`buscar.py`) y MCP local `vaultgraph`
- Multi-harness real: OpenCode, Antigravity / T3 Code y Claude Code
- Guardas de runtime + CI en Linux y Windows

**Lo siguiente (packs v2.1 / v3):**

- `_panel/` (tablero visual), `eval_memoria.py`, multi-máquina/Syncthing, cabina T3
- Y lo que el sistema real ya ha validado con el uso

---

# Demo: arranque desde cero

```bash
git clone https://github.com/javierpa95/harness-wiki mi-cerebro
cd mi-cerebro
python -B .opencode/scripts/gate.py
```

Abre la carpeta como vault de Obsidian, arranca tu harness y di:

> **`/start` o "quiero empezar"**

El onboarding te guía: configurar modelos → nombrar tu primer vault → renombrar
`ejemplo/` → primera nota v3.0 → primera entrada en `memory.md`.

---

# Cierre

- **La raíz enruta y coordina; los vaults guardan el conocimiento.**
- **Tú decides qué y por qué; los agentes ejecutan el cómo.**
- **Local-first, Markdown plano, licencia MIT.**

`github.com/javierpa95/harness-wiki`

¿Lo probamos?
