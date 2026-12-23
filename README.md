# Harness-Wiki — segundo cerebro local multi-harness sobre Obsidian

[![Versión](https://img.shields.io/badge/versi%C3%B3n-2.0.0%20en%20validaci%C3%B3n-orange.svg)](CHANGELOG.md)
[![Licencia](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)
[![checks](https://github.com/javierpa95/harness-wiki/actions/workflows/checks.yml/badge.svg)](https://github.com/javierpa95/harness-wiki/actions/workflows/checks.yml)

Plantilla **local-first** (licencia MIT) para combinar **Obsidian como interfaz humana** con una
**capa de agentes multi-harness** (**OpenCode**, **Antigravity / T3 Code** y **Claude Code**) y un
**motor determinista en Python** (solo biblioteca estándar) que mantiene tu conocimiento ordenado,
validado y enlazado.

Sin servidores, sin nube, sin cuentas y sin imponer proveedores ni modelos de IA. Todo vive en tu
disco en Markdown y JSON planos.

> **Filosofía intacta:** la raíz enruta y coordina; los vaults guardan el conocimiento.
> **Tú decides qué y por qué; los agentes ejecutan el cómo.**

> **Novedad — v2.0 (en validación, multi-harness):** el mismo repositorio funciona en OpenCode, Antigravity /
> T3 Code y Claude Code, con `agentes.json` como fuente única de modelos, esquema YAML v3.0,
> memoria en dos bloques, foco (`CONTEXTO_ACTIVO.md`), deuda (`TODO.md`), búsqueda FTS5 + grafo
> local (`vaultgraph`), gate único (`gate.py` + `guard_diff.py`), guardas deterministas en
> runtime, **`onboarding-profesor` (`/start`)** y **`harness-sistema`**. Cambios completos en
> [`CHANGELOG.md`](CHANGELOG.md) y lo diferido a packs opcionales en [`ROADMAP.md`](ROADMAP.md).

## ¿Qué problema resuelve?

Un vault de notas normal acaba convirtiéndose en un cementerio: capturas mucho, revisas poco y a
los meses tienes cientos de notas huérfanas con formatos inconsistentes. Harness-Wiki añade:

- **Enrutamiento claro** (`index.md` + `CAPTURA.md` única + un subagente acotado por vault).
- **Foco y memoria entre sesiones** (`CONTEXTO_ACTIVO.md` con tope de 3 frentes, `memory.md` en
  dos bloques y `TODO.md` con control de caducidad).
- **Validación determinista** (`config.json` v3.0 + scripts Python sin dependencias externas):
  los agentes no improvisan YAML ni rompen enlaces en silencio.
- **Portabilidad multi-harness**: puedes abrir el mismo repositorio en OpenCode, Antigravity,
  T3 Code o Claude Code obedeciendo el mismo contrato canónico (`AGENTS.md`).

## Requisitos

| Herramienta | Para qué | Nota |
|---|---|---|
| Harness compatible | Capa de agentes: [OpenCode](https://opencode.ai), Antigravity / T3 Code o Claude Code | Elige el que prefieras (o alterna entre ellos) |
| [Obsidian](https://obsidian.md) | Interfaz visual de notas y grafo | Muy recomendable; el repo funciona también sin él |
| Python 3.10+ | Scripts deterministas, búsqueda FTS5 y MCP `vaultgraph` | Solo stdlib — cero `pip install` |
| Git | Versionado, historial y rollback seguro | Recomendado (opcional) |

## Arranque en < 10 minutos

```bash
git clone https://github.com/javierpa95/harness-wiki.git
cd harness-wiki
```

1. **Abre la carpeta como vault de Obsidian** (*Abrir carpeta como vault*).
2. **Abre tu harness en la carpeta raíz** (`opencode`, Claude Code, Antigravity o T3 Code).
3. **Di al agente: `/start` o *"quiero empezar"***.
   - Al detectar un arranque limpio (`ejemplo/` presente o `agentes.json` con modelos en `null`),
     se activa **`onboarding-profesor`** (4 etapas, 8 hitos esenciales, práctica real y checklist
     en `.opencode/progreso-aprendizaje.md`):
     1. Te ayuda a revisar tus modelos en [`agentes.json`](agentes.json) y ejecutar
        `python -B .opencode/scripts/sync_agentes.py` (nunca metemos claves API en el repo).
     2. Te pregunta qué quieres organizar y **renombra `ejemplo/`** a tu primer vault real
        (carpeta, `AGENTS.md`, `index.md`, `log.md`, `TODO.md`, `config.json` y subagente).
     3. Crea tu primera nota validada y registra la primera entrada en [`memory.md`](memory.md).
     4. Puedes retomar en cualquier momento con *"¿qué me falta?"* o *"siguiente lección"*.
4. **Crea más vaults cuando los necesites:** pide *"crea un vault para X"* o usa
   `/vault crear <nombre> <para qué>` (skill `create-vault`).
5. **Ritmo diario:**
   - Todo lo suelto de tu cabeza → [`CAPTURA.md`](CAPTURA.md) (luego pide *"ordena la captura"*).
   - Tus 1–3 prioridades de hoy → [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md).
   - Tareas y deuda trazable → [`TODO.md`](TODO.md) (raíz) o `<vault>/TODO.md` (dominio).

## Soporte multi-harness

Un único contrato canónico ([`AGENTS.md`](AGENTS.md)) gobierna a todos los harnesses:

| Harness | Punto de entrada | Seguridad y guardrails | Config técnica |
|---|---|---|---|
| **OpenCode** | `.opencode/opencode.jsonc` + `.opencode/agents/` | Permisos duros por agente (`edit` acotado por vault, `task: deny` en subagentes) | Agente primario `harness-expert` |
| **Antigravity / T3 Code** | `AGENTS.md` + `.agents/` (`rules/`, `skills.json`, `plugins/`) | Hook determinista `.agents/scripts/guard_pre_tool.py` + MCP local `vaultgraph` | Skill `harness-config` |
| **Claude Code** | [`CLAUDE.md`](CLAUDE.md) (copia mínima → `AGENTS.md`) | Contrato canónico + validación por scripts | Skill `harness-config` |

Los modelos se configuran **una sola vez** en [`agentes.json`](agentes.json) (5 roles:
`orquestador`, `vault`, `ejecutor`, `auditor`, `harness`, todos con `model: null` por defecto) y
se propagan con `python .opencode/scripts/sync_agentes.py`.

## Mapa del repositorio

```text
harness-wiki/                      ← carpeta raíz (tu vault contenedor de Obsidian)
├── AGENTS.md                      # contrato canónico multi-harness (§2 carga condicional)
├── CLAUDE.md                      # puntero mínimo para Claude Code (copia, no symlink)
├── index.md                       # catálogo raíz y Regla de oro de enrutamiento
├── CONTEXTO_ACTIVO.md             # foco de trabajo (máx. 3 casillas + regla de congelación)
├── memory.md                      # Decisiones vigentes + Registro append-only
├── TODO.md                        # tareas y deuda del harness / transversales
├── CAPTURA.md                     # bandeja única del humano (los agentes no vuelcan deuda aquí)
├── config.json                    # esquema YAML v3.0 (valores cerrados y perfiles por vault)
├── agentes.json                   # fuente única de roles y modelos (model: null por defecto)
├── ROADMAP.md                     # packs opcionales previstos para v2.1+ (_panel/, etc.)
├── CHANGELOG.md                   # historial de versiones (v2.0.0 y anteriores)
├── README.md                      # esta portada
├── .opencode/                     # capa OpenCode + núcleo compartido de scripts, reglas y skills
│   ├── opencode.jsonc
│   ├── agents/                    # obsidian, harness-expert, vault-*, vault-crear, harness-auditor
│   ├── commands/                  # /start, /vault, /audita
│   ├── mcp/                       # vaultgraph.py (6 verbos locales: estado, huecos, impacto...)
│   ├── plugins/obsidian-guard/    # guarda de runtime en OpenCode (fallback TS fail-closed)
│   ├── rules/                     # memoria.md, yaml-y-plantillas.md, tareas.md
│   ├── scripts/                   # gate.py, guard_diff.py, _esquema.py, nota.py, buscar.py, check_sistema.py...
│   ├── skills/                    # catálogo de skills (ver CATALOGO.md)
│   └── skills-archivadas/         # archivo cauteloso de skills jubiladas
├── .agents/                       # puente nativo para Antigravity / T3 Code
│   ├── skills.json
│   ├── rules/                     # obsidian-bootstrap.md, t3-orquestacion.md
│   ├── plugins/obsidian-vault/    # plugin.json, hooks.json, mcp_config.json
│   └── scripts/                   # guard_pre_tool.py, run_mcp.py
└── ejemplo/                       # vault de arranque (el onboarding lo renombra a tu primer vault)
    ├── AGENTS.md
    ├── index.md
    ├── log.md
    └── TODO.md
```

## Cómo funciona la orquestación

```text
obsidian (orquestador primario)
   ├── @vault-ejemplo    → ejemplo/          (edit acotado a su carpeta, task: deny)
   ├── @vault-<tu-vault> → <tu-vault>/       (un subagente por vault)
   ├── harness-expert    → experto técnico multi-harness (OpenCode, .agents/, CLAUDE.md, T3 Code)
   ├── vault-crear       → ritual completo de alta de un vault nuevo
   └── harness-auditor   → audita contratos, índices y salud (solo lectura)
```

- **Un orquestador + un subagente por vault:** los subagentes apuntan al `AGENTS.md` de su vault
  (nunca lo copian) y no re-delegan. Si una tarea cruza vaults, el orquestador coordina en
  paralelo y teje conexiones en `relaciones.md`.
- **Motor determinista:** un solo comando (`python -B .opencode/scripts/gate.py`) agrupa
  diagnóstico de 8 categorías, integridad estructural, sincronía de `agentes.json`, enlaces rotos
  y tests `unittest`. Todo lo repetible o verificable (esquema YAML v3.0, alcance de diffs con
  `guard_diff.py`, búsqueda FTS5, caducidad de tareas, rotación de `memory.md`) se ejecuta con
  scripts de `.opencode/scripts/`, nunca "a ojo".
- **Arquitectura viva y mejora continua:** la skill `harness-sistema` explica las 4 capas del
  sistema, enlaza al repo e issues, propone 1–3 mejoras locales tras revisar `gate.py` o
  prepara borradores de issue limpios de datos privados.

## Presentación y demo

¿Quieres enseñar el sistema, compartirlo o grabarte haciendo el onboarding? Tienes la
presentación HTML interactiva publicada en **<https://javierpa95.github.io/harness-wiki/>**
(fuente en [`presentacion/index.html`](presentacion/index.html) — sin servidor, sincronizada
con la versión de `CHANGELOG.md` vía `gate.py`), el deck editable en Markdown para **Slides**
de Obsidian ([`presentacion.md`](presentacion/presentacion.md)), un tema opcional para grabar y
el [`guion.md`](presentacion/guion.md) con notas del ponente, tiempos, checklist de grabación y
el paso a paso de la demo `/start` (*"quiero empezar"*).

## Personalización y evolución

- **Esquema YAML v3.0:** edita [`config.json`](config.json) (tipos, estados, perfiles por vault) y
  valida con `python .opencode/scripts/check_schema.py --all`.
- **Modelos y proveedores:** edita [`agentes.json`](agentes.json) y ejecuta `sync_agentes.py`;
  las claves API viven siempre en la configuración global de tu harness, **nunca** en este repo.
- **Roadmap (v2.1+):** el tablero visual `_panel/`, la evaluación de memoria (`eval_memoria.py`),
  el pack multi-máquina/Syncthing y la cabina avanzada T3 Code están documentados en
  [`ROADMAP.md`](ROADMAP.md) como packs opcionales para mantener el núcleo ligero.

## Filosofía (5 principios)

1. **El conocimiento vive en su vault**, no en la raíz. La raíz enruta.
2. **Una sola fuente de verdad.** Contratos, valores cerrados y modelos nunca se duplican.
3. **Nunca un secreto en una nota.** Punteros a dónde vive la credencial, jamás su valor.
4. **Cautela y control humano.** Los agentes proponen y ejecutan lo mecánico; archivan antes de
   borrar; tú decides lo importante.
5. **Fronteras limpias.** `CAPTURA.md` es tuya; `TODO.md` es deuda trazable; `CONTEXTO_ACTIVO.md`
   limita el foco a 3 frentes; `memory.md` conserva lo que debe sobrevivir entre sesiones.

---

## English quickstart

**Harness-Wiki** is a local-first, MIT-licensed second brain template combining **Obsidian** with
a **multi-harness agent layer** (**OpenCode**, **Antigravity / T3 Code**, and **Claude Code**) and
a zero-dependency Python validation/search engine.

Clone the repo, open the folder as an Obsidian vault, launch your preferred agent harness in the
root directory, and say *"quiero empezar"* (or *"I want to get started"*). The onboarding flow
helps you configure your own models in `agentes.json` (`model: null` by default — no vendor
lock-in) and rename `ejemplo/` into your first real domain vault. See `AGENTS.md` for the
canonical contract and `ROADMAP.md` for planned v2.1+ optional packs.

## Licencia

MIT. Úsalo, modifícalo y compártelo.
