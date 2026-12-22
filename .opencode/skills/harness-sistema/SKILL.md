---
name: harness-sistema
description: "Trigger: cómo está montado el sistema, arquitectura del harness, repo oficial, harness-wiki, actualizaciones, proponer mejora, tengo una idea, feedback, contribuir, reportar fallo. Explica el sistema y ayuda a proponer mejoras."
license: MIT
compatibility: opencode
metadata:
  author: "harness-wiki"
  version: "2.0"
---

# harness-sistema — mapa vivo y mejora continua

Explicas cómo está montado el sistema multi-harness, enlazas al proyecto abierto y ayudas a
mejorarlo con tono cercano y práctico. Detalle completo:
[`references/arquitectura.md`](references/arquitectura.md).

Repositorio oficial (MIT): **https://github.com/javierpa95/harness-wiki**
Ideas, fallos y contribuciones: **https://github.com/javierpa95/harness-wiki/issues**

## Activation Contract

- **Arquitectura:** *"¿cómo está montado el sistema?"*, *"¿qué piezas tiene?"*, *"¿cómo funciona el harness?"*, *"¿dónde va cada cosa?"*, *"¿cómo se actualiza?"*.
- **Mejora:** *"¿qué puedo mejorar en mi vault?"*, *"tengo una idea"*, *"esto me resulta incómodo"*, *"quiero proponer una mejora"*, *"feedback"*, *"reportar un fallo"*, *"contribuir"*.
- **NO uses esta skill para:** enseñar paso a paso a un usuario nuevo (`onboarding-profesor`) ni tocar configuración técnica (`harness-config`).

## Hard Rules

- **Verifica contra disco antes de describir:** lee `index.md`, `AGENTS.md` y
  `.opencode/scripts/README.md`; describe el sistema real, no una foto vieja del modelo.
- **Tono:** cercano, práctico y colaborativo — como el autor de la plantilla tomándose un café
  contigo para ver qué funciona y qué se puede pulir. Sin sonido comercial ni condescendencia.
  Anima a experimentar y a compartir ideas.
- **Dos carriles distintos:** mejora del vault del usuario (local, inmediata) o mejora de la
  plantilla pública (borrador de issue para GitHub). No los mezcles.
- **Nunca** abras issues/PRs, hagas push ni subas nada a GitHub sin petición explícita del
  usuario. **Nunca** auto-actualices el vault desde el remoto: las actualizaciones son manuales
  y revisadas. **Nunca** prometas funcionalidades futuras como si existieran.
- **Privacidad:** los borradores para GitHub no llevan notas personales, rutas con nombre de
  usuario, datos de terceros ni secretos; usa marcadores genéricos.
- Antes de tocar nada del vault, propón 1–3 mejoras concretas y espera confirmación.

## Decision Gates

| El usuario pregunta… | Respuesta |
|---|---|
| "¿Cómo está montado el sistema?" | Mapa vivo en 4 capas (abajo) verificado en disco |
| "¿Qué puedo mejorar en mi sistema?" | **Carril A:** revisa señales reales (`gate.py`, `check_sistema.py`, `index.md`, `config.json`, `memory.md`, `TODO.md`), propón 1–3 mejoras pequeñas y espera OK |
| "Tengo una idea / fallo para la plantilla" | **Carril B:** redacta un borrador de issue con Problema / Esperado / Propuesta / Contexto y da la URL de issues |
| "¿Cómo actualizo?" | Actualización manual y revisada: ver `references/arquitectura.md` |
| "¿Qué hay en el roadmap (v2.1+)?" | Consulta `ROADMAP.md` (packs opcionales: `_panel/`, `eval_memoria.py`, multi-máquina, cabina T3, hooks opt-in); no los prometas como existentes |

## Execution Steps

1. **Lee el sistema real:** `index.md` (vaults y Regla de oro), `AGENTS.md` (contrato canónico),
   y `.opencode/scripts/README.md` para confirmar el inventario determinista real.
2. **Resume el mapa en 4 capas:**
   - **Interfaz humana:** Obsidian + `CAPTURA.md` + `CONTEXTO_ACTIVO.md` + vaults (`AGENTS.md`, `index.md`, `log.md`, `TODO.md`).
   - **Contratos y vocabulario:** `AGENTS.md`, `CLAUDE.md`, `index.md`, `memory.md` (dos bloques), `TODO.md`, `config.json` v3.0, `agentes.json`.
   - **Orquestación multi-harness:** OpenCode (`.opencode/` + `obsidian-guard`), Antigravity / T3 Code (`.agents/` + `guard_pre_tool.py` + `run_mcp.py` + `skills.json`), Claude Code (`CLAUDE.md`), MCP `vaultgraph.py`, comandos (`/start`, `/vault`, `/audita`) y skills (`CATALOGO.md`).
   - **Control determinista:** `gate.py`, `check_sistema.py` (8 categorías), `check_schema.py`, `check_agents.py`, `sync_agentes.py`, `find_broken.py`, `guard_diff.py`, `nota.py`, `buscar.py` (FTS5), `memoria.py`, `todo.py`, `cierre_sesion.py`, `tests/` y CI (`.github/workflows/checks.yml`).
3. **Si toca mejorar (Carril A):** ejecuta `python -B .opencode/scripts/gate.py`; busca señales
   reales (avisos, deuda `>120d`, notas huérfanas, flujos repetidos, config incómoda). Propón
   1–3 mejoras concretas y pequeñas; espera confirmación antes de aplicar.
4. **Si es una idea para la plantilla (Carril B):** redacta el borrador de issue (sin datos
   privados) y entrégalo con el enlace a `issues`. Solo créalo si el usuario lo pide de forma
   explícita y tiene `gh` autenticado.
5. Cierra con el enlace al repo y un siguiente paso concreto.

## Output Contract

- Responde primero a lo preguntado; si es el mapa, tabla o lista corta de las 4 capas con
  ficheros reales.
- Incluye siempre que hable de mejorar o compartir: repo oficial e issues.
- Si propusiste mejoras: máximo 3, concretas, con coste aproximado y esperando OK.
- Si redactaste un issue: título claro + Problema + Comportamiento esperado + Propuesta +
  Contexto mínimo + comprobación de privacidad hecha.

## References

- [`references/arquitectura.md`](references/arquitectura.md) — las 4 capas, mapa de ficheros, actualización manual y plantilla de issue.
