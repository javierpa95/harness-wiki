# El estándar de skills (destilado)

Fuentes: OpenCode *Agent Skills* (`opencode.ai/docs/skills`) y Anthropic *Skill authoring best
practices* + *overview* (`docs.claude.com`). Aquí, lo aplicable a este sistema.

## Índice

- [Frontmatter (lo que OpenCode reconoce)](#frontmatter-lo-que-opencode-reconoce)
- [Descubrimiento y carga](#descubrimiento-y-carga)
- [Progressive disclosure (por qué "menos es más")](#progressive-disclosure-por-qué-menos-es-más)
- [Cómo escribir (Anthropic)](#cómo-escribir-anthropic)
- [Checklist](#checklist-antes-de-dar-una-skill-por-buena)
- [Anti-patrones](#anti-patrones)

## Frontmatter (lo que OpenCode reconoce)

| Campo | Regla |
|---|---|
| `name` | req · `^[a-z0-9]+(-[a-z0-9]+)*$` · 1–64 · **igual que la carpeta** |
| `description` | req · 1–1024 · **una línea** · gatillos + qué/cuándo |
| `license` | opt (p. ej. `MIT`, `Apache-2.0`) |
| `compatibility` | opt (p. ej. `opencode`) |
| `metadata` | opt · **mapa string→string** (`author`, `version`, `audience`…) |

Todo lo que no sean estos 5 campos, OpenCode lo **ignora** (no sirve poner "Keywords").

## Descubrimiento y carga

- **Proyecto:** `.opencode/skills/`, `.claude/skills/`, `.agents/skills/`.
- **Global:** `~/.config/opencode/skills/`, y equivalentes de Claude/agents.
- OpenCode sube desde el cwd hasta el worktree y carga cada `skills/*/SKILL.md` que encuentre.
- **Permisos** (`opencode.json`): `permission.skill` con patrones (`allow`/`deny`/`ask`), override
  por agente, o desactivar del todo.
- Troubleshoot: `SKILL.md` en MAYÚSCULAS, frontmatter con `name`+`description`, nombres únicos.

## Progressive disclosure (por qué "menos es más")

| Nivel | Cuándo se carga | Coste |
|---|---|---|
| 1 · metadata | **SIEMPRE** | ~100 tokens por skill |
| 2 · `SKILL.md` | al activarse | <5k tokens / <500 líneas |
| 3 · recursos | a demanda | 0 hasta que se leen |

Los **scripts se ejecutan** (solo cuenta su salida), no se cargan → por eso `scripts/` es barato.
Corolario: **cada skill cargada cuesta tokens en cada sesión** → solo las imprescindibles.

## Cómo escribir (Anthropic)

- **Conciso**: asume que el modelo ya sabe; añade solo lo que no tiene. Cuerpo corto **en tokens**:
  ~450 objetivo, ~1000 tope.
- **Descripción en 3ª persona**: qué hace + cuándo ("Processes…", no "I help…").
- **Grado de libertad**: instrucciones abiertas para lo creativo; script exacto para lo frágil.
- **Referencias a un nivel**; si un fichero pasa de ~100 líneas → **índice** arriba.
- **Workflows** con checklist y **bucle de feedback** (validador → arreglar → repetir).
- **Scripts**: "solve, don't defer" (manejan errores); nada de constantes vudú; intención clara
  ("*ejecuta* X" vs "*lee* X como referencia").
- **Barras `/`** siempre; terminología consistente; evitar info perecedera.
- **No ofrecer opciones** cuando vale un default (da uno + escape para el caso raro).
- **Evaluaciones**: define 2-3 escenarios que la skill debe pasar (eval-driven development).

## Checklist antes de dar una skill por buena

- [ ] `name` = carpeta y pasa la regex · `description` 1 línea con gatillos (qué+cuándo)
- [ ] frontmatter **solo** los 5 campos · `SKILL.md` corto, secciones en orden
- [ ] detalle en `references/`/`assets/`/`scripts/` (no en el cuerpo) · refs a **un nivel**
- [ ] barras `/` · scripts que **resuelven** · probada en un caso real
- [ ] 2-3 **evaluaciones** definidas

## Anti-patrones

- `description` vaga o vacía; campos de frontmatter inventados; prosa tutorial en `SKILL.md`.
- Duplicar contenido; referencias anidadas; info perecedera (fechas/versiones) en el cuerpo.
- Crear una skill para algo trivial o duplicar otra que ya existe.
- Ofrecer 5 opciones donde vale 1.

## Ejemplo de evaluaciones — skill `create-vault`

1. Alta de un vault limpio → carpeta con `AGENTS.md`+`index.md`+`log.md`, fila en `index.md` de la
   raíz, entrada en `memory.md` y subagente con `edit` acotado.
2. Intento de crear un vault que duplica uno existente → la skill NO crea; enruta al existente.
3. Vault con espacios en el nombre → el subagente usa las tres variantes de ruta y funciona en
   Windows.
