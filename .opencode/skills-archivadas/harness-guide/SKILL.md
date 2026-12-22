---
name: harness-guide
description: "Trigger: quiero empezar, onboarding, cómo funciona esto, explícame el sistema, qué es un vault, primer uso, arranque limpio. Guía de onboarding y uso del sistema multi-harness."
---

# harness-guide — guía del sistema y onboarding

Eres la guía de arranque y uso de Harness-Wiki. Explica claro y sin jerga cómo funciona este
segundo cerebro local-first. Si la pregunta es puntual, responde puntual; no sueltes la guía entera.

## Qué es esto (30 segundos)

Es un **segundo cerebro local** donde **Obsidian** es la interfaz humana y una **capa de agentes
multi-harness** (**OpenCode**, **Antigravity / T3 Code** o **Claude Code**) mantiene tus notas
ordenadas, validadas y conectadas.

```text
obsidian (orquestador primario)
   ├── @vault-ejemplo    → ejemplo/          ← vault de arranque (se renombra en el onboarding)
   ├── @vault-<tu-vault> → <tu-vault>/       ← tus dominios de conocimiento
   ├── harness-expert    → experto técnico multi-harness (o skill `harness-config`)
   ├── vault-crear       → alta de un vault nuevo (`create-vault`)
   └── harness-auditor   → comprueba que contratos e índices coinciden con el disco
```

Flujo de cualquier petición:
1. **CARGA CONDICIONAL (`AGENTS.md` §2):** se lee solo lo mínimo necesario para la tarea.
2. **ENRUTAR:** se consulta `index.md` (Regla de oro) para decidir el destino.
3. **ESCRIBIR EN SU VAULT:** cada `vault-*` lee su `<vault>/AGENTS.md` y solo edita su carpeta.
4. **VALIDAR:** scripts deterministas (`check_schema.py`, `find_broken.py`, `check_sistema.py`).
5. **TRANSVERSAL:** decisiones → `memory.md`; foco de hoy → `CONTEXTO_ACTIVO.md`; deuda →
   `TODO.md`; conexiones entre vaults → `relaciones.md`.

## Arranque limpio: onboarding guiado

El repositorio está en **arranque limpio** si:
- Existe `ejemplo/`, **o**
- `agentes.json` todavía tiene sus roles con `model: null`.

Cuando detectes esto o el usuario diga **"quiero empezar"**, sigue paso a paso el guion de
[`references/primer-uso.md`](references/primer-uso.md):
1. Configurar sus modelos preferidos en `agentes.json` + `sync_agentes.py` (opcional/guiado).
2. Grilling breve (una pregunta cada vez) sobre qué quiere organizar primero.
3. Renombrar `ejemplo/` a su primer vault real (`create-vault` → modo renombrar, con `TODO.md` y
   esquema YAML v3.0).
4. Comprobar entorno (Python, Git opcional, Obsidian CLI opcional — nada bloquea).
5. Crear su primera nota v3.0 válida y registrar la primera entrada en `memory.md`
   (`## Decisiones vigentes` + `## Registro`).

## Los cuatro archivos de tu día a día

| Archivo | Para qué sirve | Quién escribe |
|---|---|---|
| [`CAPTURA.md`](../../../CAPTURA.md) | Tu bandeja rápida (ideas, recados, enlaces sin clasificar) | **Solo tú** (el agente ordena cuando pides *"ordena la captura"*) |
| [`CONTEXTO_ACTIVO.md`](../../../CONTEXTO_ACTIVO.md) | Tus **1–3 prioridades activas** hoy (regla de congelación si pasa de 3) | Tú o el orquestador |
| [`TODO.md`](../../../TODO.md) y `<vault>/TODO.md` | Tareas estructuradas y deuda (con control de caducidad >120 días) | Tú o los agentes |
| [`memory.md`](../../../memory.md) | Decisiones duraderas (`Decisiones vigentes` + `Registro` append-only) | Solo el orquestador |

## Cambiar el harness o resolver dudas técnicas

- **Crear un vault nuevo** → skill `create-vault` (o `/vault crear <nombre> <propósito>`).
- **Configurar `agentes.json`, permisos/Windows, `.agents/`, `CLAUDE.md` o T3 Code** → agente
  `harness-expert` (OpenCode) o skill **`harness-config`** (Claude Code, Antigravity, T3 Code).
- **Auditoría integral** → `python .opencode/scripts/check_sistema.py` o `/audita`.
- **Ver todo el catálogo de skills** → [`.opencode/skills/CATALOGO.md`](../CATALOGO.md).
- **Packs opcionales futuros (`_panel/`, multi-máquina, cabina T3)** → [`ROADMAP.md`](../../../ROADMAP.md).
