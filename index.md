---
updated: 2026-12-22
tags: [meta, orientacion, raiz]
---
# 📂 Mi cerebro — raíz

**Empieza por aquí si eres un agente o si te has perdido.**

Esta carpeta **es tu vault contenedor de Obsidian**. Dentro vive **un vault por dominio** de
conocimiento. Los ficheros de la raíz (`AGENTS.md`, `index.md`, `CONTEXTO_ACTIVO.md`, `memory.md`,
`TODO.md`, `CAPTURA.md`, `config.json`, `agentes.json`) forman el **harness compartido**:
orientan, enfocan y enrutan, pero **no guardan conocimiento de dominio**.

> ⚠️ El conocimiento vive **dentro de cada vault**, nunca suelto aquí. Ver
> [Regla de oro](#-regla-de-oro-dónde-escribo-cada-cosa).

## 🚀 ¿Primera vez aquí? (onboarding)

Esta plantilla arranca con `ejemplo/` como vault de muestra y `agentes.json` con modelos en
`null` para no imponerte proveedores. Dile a tu agente **"quiero empezar"** y te guiará paso a
paso: configurará tus modelos en `agentes.json`, te preguntará qué quieres organizar y
**renombrará `ejemplo/`** a tu primer vault real (carpeta, subagente, índices, `TODO.md` y
registros).

> **Agentes:** si `ejemplo/` aún existe o `agentes.json` tiene modelos en `null` al arrancar por
> primera vez, OFRECE el onboarding antes de ejecutar otra cosa. Guion: skill `onboarding-profesor`
> (`/start`). Mapa del sistema y mejoras: skill `harness-sistema`. Renombrado: skill `create-vault`.

## 🗂️ Los vaults

<!-- Añade una fila por cada vault que crees con la skill `create-vault`. -->

| Vault | Perfil (`config.json`) | Qué es | Su harness |
|---|---|---|---|
| **`ejemplo/`** | `comun` | Vault **de arranque**: en el primer uso se renombra a tu primer vault real (onboarding). | `AGENTS.md` · `index.md` · `log.md` · `TODO.md` |

**La diferencia en una frase:** `ejemplo/` se renombra a tu primer vault en el onboarding; los
siguientes se añaden con `/vault crear <nombre> <para qué>` o la skill `create-vault`.

### Puertas de entrada rápidas

- **🚀 Primera vez** → di al agente **`/start`** o *"quiero empezar"*: `onboarding-profesor`
  te calibra, revisa `agentes.json`, convierte `ejemplo/` en tu primer vault y lleva tu checklist
  en `.opencode/progreso-aprendizaje.md`.
- **🧭 Arquitectura y mejoras** → skill `harness-sistema`: mapa vivo en 4 capas, repo oficial,
  issues y propuestas de mejora local o para la plantilla.
- **🎯 Foco de hoy (máx. 3)** → [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md): qué tienes encima de
  la mesa ahora mismo.
- **📥 Vaciar la cabeza (solo humano)** → [`CAPTURA.md`](CAPTURA.md): todo lo suelto entra ahí;
  luego pide *"ordena la captura"*.
- **✅ Tareas y deuda** → [`TODO.md`](TODO.md) (harness y transversal) o `<vault>/TODO.md`
  (dominio concreto).
- **🧠 Decisiones transversales** → [`memory.md`](memory.md) (`Decisiones vigentes` + `Registro`
  append-only; regla en [`.opencode/rules/memoria.md`](.opencode/rules/memoria.md)).
- **🤖 Multi-harness y configuración técnica** → `.opencode/` (OpenCode), `.agents/`
  (Antigravity / T3 Code), [`CLAUDE.md`](CLAUDE.md) (Claude Code) y [`agentes.json`](agentes.json).
  Para dudas técnicas: agente `harness-expert` (OpenCode) o skill `harness-config` (cualquier
  harness).
- **➕ Crear un vault nuevo** → *"crea un vault para X"* o `/vault crear <nombre> <para qué>`
  (skill `create-vault`).
- **🗺️ Próximas versiones (`_panel/`, packs)** → [`ROADMAP.md`](ROADMAP.md).

## 🎯 Regla de oro: dónde escribo cada cosa

| Si es... | Va a... |
|---|---|
| Conocimiento de un **dominio concreto** | Su vault (`<vault>/`), actualizando `<vault>/index.md` y `<vault>/log.md` |
| Una **relación, paralelo o contradicción** entre vaults | `relaciones.md` (solo orquestador; el conocimiento sigue en su vault) |
| Una decisión **transversal** o acuerdo de trabajo | [`memory.md`](memory.md) (`Decisiones vigentes` + línea en `Registro`) |
| El **foco activo inmediato** (1–3 prioridades de ahora) | [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md) |
| Una **tarea o deuda del harness / transversal** | [`TODO.md`](TODO.md) (raíz) con fecha `[YYYY-MM-DD]` |
| Una **tarea o deuda de un dominio** | `<vault>/TODO.md` con fecha `[YYYY-MM-DD]` |
| Una **captura rápida del humano** sin clasificar | [`CAPTURA.md`](CAPTURA.md) — solo añade el humano; el agente ordena al pedirlo |
| El **YAML de una nota** (tipos, estados, campos) | Valores cerrados en [`config.json`](config.json) v3.0; validar con `check_schema.py` / `nota.py` |
| Un **secreto** (token, clave, password) | **NUNCA aquí.** Puntero a dónde vive, jamás el valor |

> ⚠️ **La raíz no guarda conocimiento.** Si dudas entre dos sitios, decide esta tabla. Si sigue
> siendo ambiguo, **pregunta** antes de escribir.

## 📋 Mapa del harness raíz

- [`AGENTS.md`](AGENTS.md) — contrato canónico (con §2 tabla de carga condicional)
- [`CLAUDE.md`](CLAUDE.md) — puntero mínimo para Claude Code (copia, no symlink)
- [`index.md`](index.md) — este catálogo y Regla de oro
- [`CONTEXTO_ACTIVO.md`](CONTEXTO_ACTIVO.md) — foco activo (3 casillas + regla de congelación)
- [`memory.md`](memory.md) — decisiones vigentes + registro append-only
- [`TODO.md`](TODO.md) — tareas y deuda de la raíz (caducidad >120 días)
- [`CAPTURA.md`](CAPTURA.md) — bandeja única del humano
- [`config.json`](config.json) — esquema YAML v3.0 y perfiles por vault
- [`agentes.json`](agentes.json) — roles y modelos (`model: null` por defecto) + `sync_agentes.py`
- `.opencode/` — agentes (`obsidian`, `harness-expert`, `vault-*`, `vault-crear`, `harness-auditor`), reglas, scripts deterministas, MCP `vaultgraph` y skills
- `.agents/` — puente nativo para Antigravity / T3 Code (`rules/`, `skills.json`, `plugins/`, `guard_pre_tool.py`)
- [`ROADMAP.md`](ROADMAP.md) — packs opcionales previstos para v2.1+ (`_panel/`, `eval_memoria.py`, multi-máquina, cabina T3)
- [`CHANGELOG.md`](CHANGELOG.md) — historial de versiones (v2.0.0 multi-harness)
- [`presentacion/`](presentacion/README.md) — deck editable del sistema, guion de ponente y demo de onboarding para grabar
