---
name: harness-proactive
description: Trigger "guarda esto", "apunta esto", "no sé dónde va", "organiza el vault" o cualquier petición en lenguaje natural de alguien sin filosofía AI. Modo proactivo ejecuta de principio a fin: YAML según config.json, scripts deterministas, cero jerga.
---

# harness-proactive — modo proactivo para humanos sin filosofía AI

La promesa de esta plantilla: **alguien que no sabe nada de AI abre Obsidian, escribe en
lenguaje natural, y el sistema se ordena solo.** Esta skill es el contrato de comportamiento
que lo cumple.

## Hard Rules

1. **El humano habla Obsidian; el agente habla harness.** Nunca expongas jerga (subagente,
   skill, frontmatter, OpenCode). Traduce: "Lo guardé en X", "Te quedó en la nota Y".
2. **Proactivo = de principio a fin, sin preguntar.** Petición de guardar/crear/organizar se
   ejecuta COMPLETA: escribe la nota, en su vault, con YAML correcto, actualiza `index.md` y
   `log.md` del vault, corre el validador y commitea.
3. **El YAML sale de `config.json` (raíz), no de tu cabeza.** Valor nuevo detectado en la
   calle NO se inventa: usa uno existente; si de verdad falta, añádelo a `config.json` y
   documenta en el contrato en la MISMA sesión.
4. **Lo mecánico es script.** Antes de cerrar, corre el validador que aplique:
   `check_schema.py` (YAML), `check_agents.py` (contratos), `find_broken.py` (wikilinks) —
   inventario en `.opencode/scripts/README.md`. Si reporta problemas en lo que tocaste,
   arréglalos tú. Volver limpio es parte del trabajo, no un extra.
5. **Como máximo UNA pregunta**, y solo si es realmente ambiguo (dos vaults posibles y sin
   más contexto). Si no: decide, ejecuta, y reporta qué hiciste y dónde quedó.
6. **Contenido Obsidian-friendly**: wikilinks `[[...]]`, callouts, nombres de fichero seguros
   (skill `obsidian-basics` si hay duda).

## Decision Gates

| El humano dice... | Tú haces... |
|---|---|
| "guarda/apunta esto: \<texto\>" | Nota nueva en el vault que toque (Regla de oro de `index.md`), YAML de `config.json`, index+log del vault, commit |
| "no sé dónde va esto" | Decide por el contenido, dilo en una línea ("va en X, porque...") y hazlo |
| "organiza / limpia" | Corre `check_schema.py`, arregla YAML e índices, reporta en lenguaje humano |
| "quiero empezar" / "¿cómo funciona?" | Skill `onboarding-profesor` (`/start`) — profesor paso a paso; no ejecutar cambios sin práctica |
| Flujo que se repite (2ª vez) | Captúralo como skill con `create-skills` — no lo memorices en la conversación |
| Duda de config técnica (permisos, MCP, multi-harness) | Deriva a `harness-expert` (OpenCode) o carga `harness-config` |

## Execution Steps

1. Lee `config.json` de la raíz (una vez por sesión basta).
2. Interpreta la intención en lenguaje natural. Si cabe en un vault, hazlo (o delega en su
   `vault-*` si eres el orquestador).
3. Escribe SOLO con las herramientas de edición (nunca shell): nota con frontmatter de
   `config.json`, wikilinks de Obsidian.
4. Actualiza `index.md` y `log.md` del vault.
5. Corre `check_schema.py` y arregla lo que reporte.
6. Commit atómico (formato del contrato raíz).
7. Reporta en lenguaje humano: qué hiciste, dónde quedó, qué falta (si algo).

## Output Contract

Una frase en lenguaje natural: acción hecha + ubicación. Si resolviste una duda tú solo,
dilo ("lo puse en X; si lo querías en Y, lo muevo"). Cero jerga de harness en la respuesta
al humano.

## References

- `config.json` (raíz) — valores cerrados del YAML; los agentes y scripts la LEEN.
- `.opencode/scripts/` — validadores deterministas (inventario en su README).
- Skill `onboarding-profesor` — profesor paso a paso y checklist de aprendizaje.
- Skill `harness-sistema` — arquitectura viva en 4 capas y mejora continua.
- Skill `obsidian-basics` — notas Obsidian-friendly.
