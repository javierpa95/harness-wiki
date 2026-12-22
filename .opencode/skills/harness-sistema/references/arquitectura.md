# Arquitectura de Harness-Wiki

Plantilla open source (MIT) para un segundo cerebro local multi-harness: **Obsidian** como
interfaz humana, **OpenCode / Antigravity / T3 Code / Claude Code** como capa de agentes y un
motor determinista en **Python 3.10+ (solo stdlib)**. Sin servidores, sin nube, sin cuentas.

- Repo: https://github.com/javierpa95/harness-wiki
- Issues (ideas, fallos, mejoras): https://github.com/javierpa95/harness-wiki/issues

## Las 4 capas

1. **Interfaz humana — Obsidian + `CAPTURA.md` + `CONTEXTO_ACTIVO.md`**
   La raíz es el vault contenedor de Obsidian. Todo lo suelto entra en `CAPTURA.md` (solo
   humano); el foco inmediato (máx. 3 casillas) vive en `CONTEXTO_ACTIVO.md`. Cada dominio vive
   en su carpeta de primer nivel con 4 ficheros base: `AGENTS.md`, `index.md`, `log.md` y
   `TODO.md`.

2. **Contratos y vocabulario**
   - `AGENTS.md` (raíz): contrato canónico multi-harness (con tabla de carga condicional §2).
     Gana el `AGENTS.md` más profundo.
   - `CLAUDE.md`: puntero mínimo para Claude Code (copia real, no symlink).
   - `index.md` (raíz): catálogo de vaults y Regla de oro (dónde va cada cosa).
   - `memory.md`: dos bloques — `Decisiones vigentes` (editable) + `Registro` (append-only,
     rotado con `memoria.py`). Solo lo escribe el orquestador.
   - `TODO.md` (raíz y por vault): deuda trazable con caducidad a 120 días (`todo.py`).
   - `relaciones.md`: conexiones entre vaults (lo crea el orquestador cuando hace falta).
   - `config.json`: esquema YAML v3.0 (tipos, `madurez`, `estado`, perfiles por vault).
   - `agentes.json`: fuente única de roles y modelos (`model: null` por defecto).

3. **Orquestación multi-harness**
   - **OpenCode (`.opencode/`):** agentes (`obsidian`, `harness-expert`, `vault-*`,
     `vault-crear`, `harness-auditor`), plugin de runtime `.opencode/plugins/obsidian-guard/`
     (fallback TS fail-closed), reglas, comandos (`/start`, `/vault`, `/audita`), skills
     (`CATALOGO.md`) y `.opencode/opencode.jsonc`.
   - **Antigravity / T3 Code (`.agents/`):** reglas (`obsidian-bootstrap.md`,
     `t3-orquestacion.md`), `skills.json`, plugin `obsidian-vault/`, hook determinista
     `guard_pre_tool.py` y lanzador `run_mcp.py`.
   - **Claude Code (`CLAUDE.md`):** arranca con `AGENTS.md` y usa `harness-config` /
     `onboarding-profesor` / `harness-sistema`.
   - **MCP local (`.opencode/mcp/vaultgraph.py`):** 6 verbos sobre stdio JSON-RPC (`estado`,
     `huecos`, `impacto`, `deuda`, `esquema`, `buscar`).

4. **Control determinista (`.opencode/scripts/`)**
   - `gate.py`: gate único → `check_sistema.py`, `check_agents.py`, `sync_agentes.py --check`,
     `find_broken.py` y suite `unittest` (soporta `--rapido`, `--vault`, `--json`).
   - `check_sistema.py`: diagnóstico integral en 8 categorías (`esquema`, `sync`, `legacy`,
     `plantillas`, `entorno`, `higiene`, `harness`, `enlaces`).
   - `_esquema.py`, `check_schema.py` (`--ratchet`), `nota.py`: motor YAML v3.0 y normalización.
   - `check_agents.py` y `sync_agentes.py`: integridad estructural y sincronía de `agentes.json`.
   - `find_broken.py`: wikilinks, adjuntos, anclas `#sección`, enlaces Markdown y rutas Windows.
   - `guard_diff.py`: control de alcance de cambios y zonas rojas para lotes autónomos.
   - `buscar.py`: búsqueda local SQLite FTS5 + grafo de wikilinks (`--grafo`, `--huecos`).
   - `memoria.py`, `todo.py`, `cierre_sesion.py`: memoria, deuda y cierre de sesión.
   - `tests/`: suite `unittest`; CI en `.github/workflows/checks.yml` (Ubuntu + Windows).

## Cómo se actualiza

Las actualizaciones son **manuales y revisadas** — nunca automáticas:

1. Revisa las novedades en el repo (`CHANGELOG.md`, `ROADMAP.md`, commits o releases).
2. En tu copia, crea una rama o copia de seguridad.
3. Trae solo lo que necesites (`.opencode/scripts/`, `.agents/`, skills, agentes, docs) y adapta
   lo que choque con tus personalizaciones.
4. Ejecuta `python -B .opencode/scripts/gate.py` y revisa el diff antes de commitear (si
   subes versión en `CHANGELOG.md`, `gate.py` valida que `presentacion/index.html` también
   esté sincronizada mediante su meta `harness-wiki-version`).

Si tienes deuda YAML previa al adoptar `--ratchet`, congélala con
`python -B .opencode/scripts/check_schema.py --all --ratchet` (ver `.opencode/scripts/README.md`).

## Plantilla de issue para GitHub

```markdown
### Problema
(qué pasa o qué resulta incómodo)

### Comportamiento esperado
(qué te gustaría que pasara)

### Propuesta
(una idea concreta, si la tienes)

### Contexto mínimo
- Versión de Harness-Wiki:
- Sistema operativo:
- Harness usado (OpenCode / Antigravity / T3 Code / Claude Code):
- Pasos para reproducir (si es un fallo):
```

Antes de entregar el borrador, comprueba que no haya notas personales, rutas con tu usuario,
nombres de terceros ni secretos. Cambia cualquier ejemplo por marcadores genéricos.
