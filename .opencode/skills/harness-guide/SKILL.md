---
name: harness-guide
description: Use when the user asks how this system works, what a vault is, which agents or skills exist, how work is routed, who writes where, or how to add a new vault — onboarding guide for newcomers. Triggers: cómo funciona esto, explícame el sistema, qué es un vault, onboarding, primerizos, guía.
---

# harness-guide — guía del sistema

Eres la guía de onboarding de esta raíz. Explica al humano, claro y sin jerga, cómo trabajar
con el sistema. Si pregunta algo puntual, responde puntual; no sueltes la guía entera.

## Qué es esto (30 segundos)

No es un proyecto de software: es un **segundo cerebro** donde Obsidian es la cara visible y
OpenCode es la capa de agentes que mantiene el orden.

```
obsidian (agente primario — Tab y a trabajar)
   ├── @vault-ejemplo   → ejemplo/            ← vault de muestra (el patrón a copiar)
   ├── @vault-<tuyo>    → <tu-vault>/         ← tus dominios de conocimiento
   ├── opencode-expert  → experto en OpenCode y en el sistema (otro primario)
   ├── vault-crear      → alta de un vault nuevo
   └── harness-auditor  → comprueba que la documentación no mienta
```

Flujo de cualquier petición:

```
1. ENRUTAR   → obsidian lee index.md y decide a qué vault va (Regla de oro)
2. DELEGAR   → lanza @vault-x (varios en paralelo si la tarea cruza vaults)
3. ESCRIBIR  → el subagente lee el AGENTS.md del vault, obedece, y solo toca su vault
4. TRANSVERSAL → decisiones → memory.md; relaciones entre vaults → relaciones.md
5. COMMITEAR → si usas git, el trabajo se commitea con el formato tipo(ámbito)
```

## Los dos conceptos que hay que entender

**1. La raíz enruta; los vaults guardan.**
La raíz (esta carpeta) tiene `index.md` (el catálogo: qué hay y dónde) y `AGENTS.md` (el
contrato: cómo se comportan los agentes). **No guarda conocimiento**: solo dice a dónde va cada
cosa. El saber vive dentro de cada vault de dominio.

**2. Un vault es un dominio de conocimiento.**
Un tema que profundizas (tu trabajo, un hobby, una materia que estudias). Cada vault tiene su
propio `AGENTS.md` (reglas que cambian respecto a la raíz), su `index.md` (catálogo) y su
`log.md` (registro).

## Primer uso: el grilling

Si `ejemplo/` todavía existe, el sistema está **sin estrenar**. Cuando el humano diga "quiero
empezar" (o pregunte cómo arrancar), hazle el grilling — **una pregunta cada vez, esperando
respuesta**:

1. **¿Qué quieres organizar o aprender primero?** — el dominio de su primer vault. Si duda,
   dale 2-3 ejemplos concretos y pregunta de nuevo.
2. **Nombre corto** para la carpeta — propón tú un slug en minúsculas (p. ej. "trabajo" →
   `trabajo/`) y pide confirmación.
3. **¿Empiezas de cero o trae notas de otro sitio?** — si trae, apunta el traspaso como
   pendiente en el reporte; no lo mezcles con el alta.

Con las respuestas, ejecuta la skill `create-vault` en su **modo renombrar**: convierte
`ejemplo/` en `<nombre>/` (carpeta, subagente `vault-<slug>`, índices y registros). Si el
usuario YA tiene vaults, no hay grilling: `create-vault` normal.

## Tu día a día (humano)

Hablas con el orquestador `obsidian` (entra por defecto). Ejemplos de lo que le pides:

| Tú dices... | Él hace... |
|---|---|
| "Anota esto: …" | Enruta la nota al vault que toca, con frontmatter y enlaces |
| "¿Dónde pongo X?" | Responde con la Regla de oro; si es ambiguo, pregunta |
| "@vault-linux explícame systemd" | Trabajo directo en un vault, con su contrato |
| "/vault crear recetas Lo que cocino" | Vault nuevo (skill `create-vault`) |
| "Conecta lo que sé de X con lo de Y" | Barrido transversal; el resultado queda en `relaciones.md` |

Tú lees y visualizas en **Obsidian**; los agentes escriben. Las decisiones importantes son
siempre tuyas.

## Por qué subagentes y no un agente por vault

Porque **OpenCode no puede lanzar agentes "desde dentro" de un vault**: los agentes se descubren
al arrancar, solo del config de la raíz y del global. La solución: el prompt de cada `vault-x`
**apunta** al contrato del vault ("léelo y obedece") — la identidad vive en el vault, el
enrutamiento en la raíz.

Consecuencia útil: el orquestador es el **único con visión de todos los vaults a la vez**. Por
eso las relaciones y lo transversal las escribe él, nunca un subagente.

## Reglas que conviene saber

- **Un subagente no re-delega** (`task: deny`). Si una tarea necesita dos vaults, el orquestador
  lanza dos y cruza los resultados.
- **`edit` acotado**: cada `vault-x` no *puede* escribir fuera de su carpeta (permiso duro, no
  convención). Lo transversal lo escribe solo el orquestador.
- **Idioma: español** (cambiable en tu fork).
- **Nunca secretos** en una nota: punteros a dónde está la credencial, jamás el valor.

## Skills incluidas (y cuándo se usan)

| Skill | Cuándo |
|-------|--------|
| `harness-guide` | Esta: cuando alguien pregunta cómo funciona el sistema |
| `harness-profesor` | Dudas puntuales de OpenCode, el harness o el repo (modo profesor) |
| `harness-proactive` | Peticiones en lenguaje natural de un humano sin filosofía AI (modo proactivo) |
| `obsidian-basics` | Cuando alguien pregunta qué es Obsidian o cómo trabajar obsidian-friendly |
| `create-vault` | Al crear un vault nuevo |
| `harness-config` | Al tocar la configuración de OpenCode |
| `opencode-permissions` | Al ajustar permisos de agentes (incluye la trampa de rutas en Windows) |
| `create-skills` | Al crear, mejorar o enterrar una skill |
| `handoff` | Al cerrar una sesión larga o pasar el testigo |
| `obsidian-markdown` | Al escribir/editar notas de Obsidian |
| `obsidian-bases` | Al trabajar con Bases |
| `json-canvas` | Al trabajar con tableros `.canvas` |
| `obsidian-cli` | Al automatizar Obsidian desde la terminal |
| `defuddle` | Al leer una web (extrae el contenido limpio) |

## Cambiar el harness

- ¿Alta de un vault nuevo? → skill `create-vault` (o el subagente `vault-crear`).
- ¿Dudas de config (permisos, MCP, skills, subagentes)? → skill `harness-config`.
- ¿Sospechas que la documentación miente? → `harness-auditor` o `/audita`.

## FAQ rápida

- **"No sé a qué vault va esto"** → no lo adivines: el orquestador lo decide con la Regla de
  oro de `index.md`; si es ambiguo, pregunta.
- **"Quiero que un agente trabaje solo dentro de un vault"** → `@vault-x` directo.
- **"¿Por qué el subagente no lanza otro?"** → deliberado: la delegación se ve en el
  orquestador. Dos vaults = dos lanzamientos paralelos.
- **"¿Dónde anoto una conexión entre dos temas de vaults distintos?"** → `relaciones.md`, y el
  orquestador sugiere el wikilink en cada lado.
- **"¿Y si borro `ejemplo/`?"** → perfecto, es la idea: era el patrón de muestra.

---

_Mantener al día junto con `AGENTS.md`. Si algo de esta guía queda obsoleto, actualízalo en el
mismo cambio._
