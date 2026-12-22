---
updated: 2026-12-22
tags: [meta, raiz, harness, contrato]
---
# AGENTS.md — contrato canónico de la raíz

**Normas comunes a todos los agentes que trabajan aquí, en cualquier harness** (OpenCode,
Antigravity, T3 Code o Claude Code). Si otro fichero de orientación lo contradice, **gana este**.

> Este fichero es el **contrato** (cómo comportarse). El **catálogo y la Regla de oro** (qué hay
> y dónde va cada cosa) viven en [`index.md`](index.md) y no se repiten aquí.

## 1. Jerarquía de ficheros (qué fichero manda)

| Fichero (raíz) | Rol | Quién escribe |
|---|---|---|
| [`AGENTS.md`](AGENTS.md) | **Contrato canónico** — reglas universales | Orquestador / humano |
| [`CLAUDE.md`](CLAUDE.md) | Puntero mínimo para Claude Code (copia, no symlink; gana `AGENTS.md`) | Espejo de `AGENTS.md` |
| [`index.md`](index.md) | **Catálogo raíz** — inventario de vaults y Regla de oro | Orquestador |
| [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md) | **Foco activo** — máx. 3 casillas + regla de congelación | Humano u orquestador |
| [`memory.md`](memory.md) | **Memoria transversal** — `Decisiones vigentes` + `Registro` append-only | Solo orquestador |
| [`TODO.md`](TODO.md) | **Deuda y tareas del harness / transversales** (caduca >120 d) | Humano u orquestador |
| [`CAPTURA.md`](CAPTURA.md) | **Bandeja única del humano** — entrada rápida sin clasificar | Solo añade el humano |
| [`config.json`](config.json) | **Esquema YAML v3.0** — valores cerrados y perfiles por vault | Cambio explícito + scripts |
| [`agentes.json`](agentes.json) | **Fuente única de roles y modelos** (`model: null` por defecto) | Usuario / `harness-expert` |
| [`README.md`](README.md) / [`ROADMAP.md`](ROADMAP.md) / [`CHANGELOG.md`](CHANGELOG.md) | Portada humana, packs previstos v2.1+ y historial de versiones (no son contrato) | Documentación |

**Dentro de cada vault (`<vault>/`):** cuatro ficheros base — `AGENTS.md` (solo lo que cambia
respecto a la raíz), `index.md` (catálogo), `log.md` (registro append-only) y `TODO.md` (tareas
de ese dominio).

**Regla de profundidad:** **gana el `AGENTS.md` más profundo** (vault sobrescribe a raíz;
subcarpeta a vault). **No pongas un `AGENTS.md` en cada carpeta**; créalo solo si el agente debe
comportarse *distinto* que en la carpeta padre. Un contrato desactualizado miente con autoridad y
gana por profundidad.

## 2. Tabla de carga condicional (qué leer al empezar)

**No leas todo el repositorio por defecto.** En consultas puntuales carga solo lo necesario:

| Situación / petición | Qué leer obligatorio | Qué NO cargar salvo necesidad |
|---|---|---|
| **Arranque limpio** (`ejemplo/` existe o `agentes.json` con modelos `null`) o *"quiero empezar"* / `/start` | `onboarding-profesor` (`references/guion-arranque.md`) + `index.md` | Resto de skills o notas |
| **Arquitectura, repo público o mejoras** | `harness-sistema` + `index.md` + `.opencode/scripts/README.md` | Notas de dominio |
| **Consulta puntual** sobre un tema o nota | `index.md` raíz → `index.md` del vault (o `buscar.py` / MCP `vaultgraph`) | `memory.md`, `TODO.md`, `CONTEXTO_ACTIVO.md`, otros vaults |
| **Inicio de sesión / retomar trabajo** | `index.md` raíz + `CONTEXTO_ACTIVO.md` + `## Decisiones vigentes` de `memory.md` | Historial completo de `memory.md` ni todos los vaults |
| **Crear o editar notas** en un vault | `<vault>/AGENTS.md` + `<vault>/index.md` + bloque aplicable de `config.json` | Otros vaults, `ROADMAP.md`, historial de `memory.md` |
| **Ordenar bandeja** (*"ordena la captura"*) | `CAPTURA.md` + `index.md` raíz (Regla de oro) + `index.md` de vaults destino | Notas individuales no implicadas |
| **Decisión transversal / cambio de harness** | `memory.md` (vigentes + cola) + `.opencode/rules/memoria.md` + `harness-config` | Notas de dominio |
| **Tareas y deuda** (*"pendientes"*, *"¿qué caducó?"*) | `TODO.md` (raíz / vault) o `python .opencode/scripts/todo.py --check` | Historial de logs |
| **Auditoría o salud del sistema** | `gate.py` (`check_sistema.py`, `check_schema.py`, `check_agents.py`, `sync_agentes.py --check`, `find_broken.py`, `tests/`) | Revisión manual antes del diagnóstico |

## 3. Commits (genéricos y atómicos)

Git es **recomendado pero opcional**. Si el repo tiene Git activo, el agente que hace el trabajo
commitea — o agrupa commits con `cierre_sesion.py` si el usuario prefiere revisar antes.

```text
tipo(ámbito): qué se hizo, en imperativo y en minúscula
```

| Tipo | Cuándo usarlo |
|---|---|
| `feat` | Nota nueva, vault nuevo o capacidad nueva del harness |
| `docs` | Ampliar, aclarar o corregir notas o documentación |
| `fix` | Corregir un error, enlace roto, YAML inválido o fallo de script |
| `refactor` | Reorganizar, mover, renombrar o archivar sin perder contenido |
| `chore` | Mantenimiento: índices, `.gitignore`, permisos, rotación de memoria |

El **ámbito** es libre y descriptivo (nombre del vault, `harness`, `scripts`, `skills`, `raiz`),
sin vocabularios cerrados privados.

```text
feat(estudio): añadir zettel sobre repaso espaciado
fix(scripts): corregir detección de anclas en Windows
chore(memoria): rotar entradas antiguas de memory.md
```

- **Commit atómico:** un commit = una unidad coherente (si necesita *"y"*, son dos commits).
- **Un solo repo en la raíz:** nunca ejecutar `git init` dentro de un vault.
- **Nunca `git push --force`** ni reescritura destructiva del historial sin instrucción explícita.

## 4. Innegociables

1. **Idioma: español** por defecto en notas y conversación (cambiable en tu fork; consistente).
2. **Nunca un secreto en ningún fichero versionado.** Cero tokens, API keys ni credenciales
   (`.env*`, `_claves/`, `credentials/`, `_private/`, `_local/`, `_no-sync/`, `*.key`, `*.pem`). Punteros a dónde vive la credencial, jamás su valor.
3. **El conocimiento vive en su vault, nunca en la raíz.** La raíz enruta y coordina.
4. **Nunca escribir ficheros vía shell.** Prohibido modificar archivos con `>`, `>>`,
   `Set-Content`, `Out-File`, `WriteAllText`, `tee` o heredocs a disco: un fallo a medias corrompe
   el fichero. La shell lee y ejecuta herramientas; para contenido, usa **siempre** las
   herramientas nativas de edición del harness.
5. **Una edición a la vez por fichero.** No lances ediciones paralelas sobre el mismo archivo; lee
   el estado actual antes de editar y verifica en disco si algo falló a medias.
6. **Higiene de entornos:** nunca `.venv/` dentro de un vault; notebooks sin salidas; temporales
   fuera de Git (`.opencode/state/`, `_local/`, `_no-sync/`, `_artefactos/`).

## 5. Cautela en refactor, foco y memoria transversal

- **Cautela en refactor (no borrar a ciegas):** archiva antes de destruir (p. ej.
  `.opencode/skills-archivadas/` para skills jubiladas). Antes de mover o renombrar notas, mide
  referencias (`buscar.py` / MCP `vaultgraph` → `impacto`) y pasa `find_broken.py` después. Todo
  borrado (`rm`, `del`, `Remove-Item`) requiere confirmación explícita.
- **Foco activo (`CONTEXTO_ACTIVO.md`):** máximo **3 casillas activas**. Para abrir una cuarta,
  cierra o congela una de las tres moviendo su siguiente paso a `TODO.md`. Casilla sin avance >14
  días → proponer reactivar o congelar.
- **Memoria transversal (`memory.md`):** dos bloques — `## Decisiones vigentes` (editable, foto
  actual) + `## Registro` (estrictamente append-only: `- [YYYY-MM-DD] tipo | resumen`, con tipos
  `decision`, `acuerdo`, `harness`, `aprendizaje`, `pendiente`, `resuelto`). Solo escribe el
  orquestador. Rotación de entradas antiguas con `memoria.py rotar` según
  [`.opencode/rules/memoria.md`](.opencode/rules/memoria.md).

## 6. Arquitectura multi-harness y `agentes.json`

Un único núcleo funciona de forma nativa en tres familias de harnesses sin duplicar contratos:

| Harness | Entrada | Seguridad / guardrails |
|---|---|---|
| **OpenCode** | `.opencode/opencode.jsonc` + `.opencode/agents/` | Permisos duros (`edit` acotado por vault, `task: deny` en subagentes) + plugin `.opencode/plugins/obsidian-guard/` |
| **Antigravity / T3 Code** | `AGENTS.md` + `.agents/` (`rules/`, `skills.json`, `plugins/`) | Hook determinista `.agents/scripts/guard_pre_tool.py` + MCP `vaultgraph` |
| **Claude Code** | `CLAUDE.md` → `AGENTS.md` | Contrato canónico + skill `harness-config` (sin selector de agente) |

- **Fuente única de roles (`agentes.json` + `sync_agentes.py`):** 5 roles (`orquestador`, `vault`,
  `ejecutor`, `auditor`, `harness`) con **`model: null` por defecto** para no imponer proveedores.
  El usuario rellena sus modelos y ejecuta `sync_agentes.py`; `sync_agentes.py --check` verifica
  sincronía.
- **Agentes principales y subagentes:**
  - `obsidian` (primary): enruta según `index.md`, delega en `vault-*`, escribe `memory.md` y
    `relaciones.md`, detecta arranque limpio y guía onboarding.
  - `harness-expert` (primary): experto técnico multi-harness (`agentes.json`, `.opencode/` y
    trampa de permisos en Windows, `.agents/` + `guard_pre_tool.py`, `CLAUDE.md`, T3 Code —
    `delegate_task` vs `t3_thread_launch`). En harnesses sin selector de agente primario, este
    conocimiento vive en la skill **`harness-config`**.
  - `vault-*` (subagent): uno por vault; **apunta** al `<vault>/AGENTS.md` (nunca lo copia), tiene
    `edit` acotado a su carpeta y `task: deny`.
  - `vault-crear` (subagent) / skill `create-vault`: ritual completo de alta de un vault nuevo
    (carpeta, `AGENTS.md`, `index.md`, `log.md`, `TODO.md`, alta raíz, `config.json`, subagente).
  - `harness-auditor` (subagent): solo lectura; contrasta contratos e índices contra el disco.
- **Onboarding automático:** si existe `ejemplo/` o `agentes.json` tiene modelos en `null` (o el
  usuario dice *"quiero empezar"* o `/start`), guía el arranque con `onboarding-profesor`
  (4 etapas, 8 hitos y checklist en `.opencode/progreso-aprendizaje.md`). Para mapa del sistema
  y propuestas de mejora, usa `harness-sistema`.

## 7. `TODO.md` y `CAPTURA.md` (frontera de trabajo)

| Fichero | Quién añade | Qué entra |
|---|---|---|
| [`CAPTURA.md`](CAPTURA.md) | **Solo el humano** | Ideas, recados y pensamientos sueltos (se procesa solo al pedir *"ordena la captura"*) |
| [`TODO.md`](TODO.md) | Humano u orquestador | Tareas y deuda del **harness** o **transversal** (`- [ ] [YYYY-MM-DD] ...`) |
| `<vault>/TODO.md` | Humano o `vault-*` | Tareas y deuda de **ese dominio** (`- [ ] [YYYY-MM-DD] ...`) |

- **Prohibido volcar deuda de agentes en `CAPTURA.md`.** Todo pendiente detectado por un agente va
  a `TODO.md` (raíz o vault) con fecha.
- **Caducidad (>120 días):** `todo.py --check` señala tareas envejecidas para ejecutar, replantear
  o descartar explícitamente con el humano.

## 8. Esquema YAML v3.0 (`config.json` y motor determinista)

Los valores cerrados del frontmatter viven en [`config.json`](config.json) (v3.0) y se validan con
un motor único compartido (`.opencode/scripts/_esquema.py`, solo stdlib Python):

- **Requeridos en toda nota nueva (`schema_base.requeridos_nueva_nota`):** `tipo` y `created`
  (`YYYY-MM-DD`). Fechas canónicas: `created`, `updated` (se aceptan temporalmente fechas legacy
  `fecha`, `fecha_creacion`, `fecha_actualizacion`).
- **Tipos base (`comun.tipos`):** `zettel`, `moc`, `recurso`, `todo`, `tema`, `persona`,
  `proyecto`, `tarea`, `libro`, `plantilla`, `estado`, `herramienta`.
- **`estado` acotado:** solo válido para `estado_solo_para_tipos` (`tarea`, `proyecto`).
  Las notas de conocimiento usan `madurez` cuando aplique.
- **Claves prohibidas:** nunca `type`, `status`, `alias`, `date` ni claves con mayúsculas
  (`migracion_alias`, `migracion_tipos_en` y `migracion_madurez` asisten la normalización).
- **Perfiles por vault:** `config.json` → `vaults` mapea cada vault a su perfil (por defecto
  `"comun"`). Cambiar valores = editar `config.json` y documentarlo en la misma sesión.
- **Scripts deterministas:** `gate.py`, `guard_diff.py`, `nota.py` (`crear`, `validar`, `normalizar`, `types-json`),
  `check_schema.py` (`--all`, `--vault`, `--ratchet`, `--out`), `check_sistema.py`, `find_broken.py`,
  `buscar.py` y MCP `vaultgraph.py`.
- **Con humanos no técnicos:** aplica **`harness-proactive`** — ejecuta el ciclo completo (YAML,
  índices, validación, commit) y responde sin jerga.
