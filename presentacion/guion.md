---
updated: 2026-12-16
tags: [presentacion, guion, demo, onboarding]
---
# Guion de la presentación y de la demo

Notas del ponente para grabar el vídeo con [`presentacion.md`](presentacion.md). Cada bloque
corresponde a una slide (separadas por `---` en el deck). Duraciones aproximadas para un vídeo
de **12–15 minutos** + demo de onboarding.

## Antes de grabar — checklist

- [ ] Clon limpio del repo en una carpeta sin datos personales, p. ej. `demo-harness/`:
      `git clone https://github.com/javierpa95/harness-wiki.git demo-harness`
- [ ] Abrir esa carpeta como **vault de Obsidian** (no el repo con tus notas).
- [ ] Tener el harness listo en la raíz del clon (OpenCode, Claude Code o T3 Code), con un
      modelo configurado (si no, el onboarding también funciona con `model: null`).
- [ ] Terminal abierta en la raíz del clon, con `python .opencode/scripts/check_sistema.py`
      ya probado una vez.
- [ ] Activar el plugin de Slides de Obsidian: *Ajustes → Plugins principales → Slides*.
      (Opcional: copiar [`obsidian-slides-theme.css`](obsidian-slides-theme.css) a
      `.obsidian/snippets/` y activarlo como snippet.)
- [ ] Segunda pantalla o móvil con este `guion.md`; así no partes la atención ni cambias ventanas.
- [ ] Grabar a **16:9 / 1080p**, con el modo ventana maximizado y sin notificaciones.
- [ ] **No mostrar** claves API, `.env`, rutas con tu usuario si no quieres, ni datos de pacientes.

## Estructura y tiempos

| Bloque | Slides | Duración |
|---|---|---|
| Gancho y problema | 1–2 | 1:30 |
| Idea y filosofía | 3–4 | 2:00 |
| Anatomía: raíz y vault | 5–8 | 3:00 |
| Flujo, memoria y carga condicional | 9–11 | 2:00 |
| Motor, multi-harness, agentes y skills | 12–16 | 3:00 |
| Seguridad, estado y lo que viene | 17–18 | 1:30 |
| Demo de onboarding | 19 | 5–7 |
| Cierre | 20 | 0:30 |

---

## Slide a slide

### 1. Portada
- "Hoy te enseño Harness-Wiki: una plantilla local para convertir Obsidian en un segundo
  cerebro que entienden los agentes."
- Tres piezas: "Obsidian como interfaz, agentes como equipo, Python como inspector."
- Aviso: "Es local-first: Markdown y JSON en tu disco, licencia MIT."

### 2. El problema
- No vendas el sistema aún: describe el dolor.
- "Capturas mucho, pero revisas poco. Cada agente inventa su YAML. Las decisiones viven en el
  chat. Y el contexto de ayer no está en ninguna parte."
- Cierre: "Esto no es un problema de Obsidian; es un problema de contrato."

### 3. La idea en una frase
- Di despacio la frase: "**La raíz enruta y coordina. Los vaults guardan el conocimiento. Tú
  decides qué y por qué; los agentes ejecutan el cómo.**"
- Explica cada pieza en 10 segundos.
- "Sin servidores, sin cuentas, sin nube. Licencia MIT."

### 4. Filosofía: 5 principios
- No leas los cinco de carrerilla; destaca dos:
  - "El conocimiento vive en su vault. La raíz no guarda notas."
  - "Fronteras limpias: CAPTURA es mía, TODO es deuda, CONTEXTO es foco, memoria son
    decisiones."
- "El resto son consecuencias: una sola fuente de verdad, cero secretos, cautela y control
  humano."

### 5. Anatomía de la raíz
- Recorre la tabla como un mapa, no como inventario.
- Señala: "`AGENTS.md` dice cómo; `index.md` dice qué hay y dónde va cada cosa; `memory.md`
  guarda decisiones; `CAPTURA.md` es solo mía."
- "`agentes.json` dice qué modelo usa cada rol, y `config.json` los valores cerrados del YAML."

### 6. Un vault = 4 ficheros
- Muestra el árbol: "AGENTS, index, log y TODO. Nada más y nada menos."
- "Cada carpeta con `AGENTS.md` es un vault; no hay carpetas de relleno."
- "Regla de profundidad: si el contrato del vault contradice al de la raíz, gana el del
  vault. Por eso no ponemos `AGENTS.md` en cada subcarpeta: solo donde el agente deba
  comportarse distinto."

### 7. Contrato, catálogo, registro
- "Esta es la tríada del sistema: cómo, qué hay, qué pasó."
- "El prompt de un subagente no copia el contrato: **apunta** a él. Una sola verdad."
- Frase para guardar: "Un contrato desactualizado miente con autoridad y gana por profundidad."

### 8. La Regla de oro
- "Esta tabla es la que resuelve el 90 % de las confusiones: ¿dónde escribo esto?"
- Lee dos ejemplos: conocimiento → su vault; decisión transversal → `memory.md`.
- "Y la última fila: un secreto, nunca aquí."

### 9. Flujo diario en 4 movimientos
- Cuenta una historia de un día cualquiera: capturo una idea, digo "ordena la captura", el
  agente la enruta, fijo el foco, cierro con `cierre_sesion.py`.
- "Los agentes nunca ensucian mi CAPTURA con su deuda técnica."

### 10. Memoria que sobrevive
- "Dos bloques con reglas opuestas: `Decisiones vigentes` es la foto actual y se edita;
  `Registro` es append-only y nunca se reescribe."
- "Solo lo escribe el orquestador. Si crece, `memoria.py rotar` archiva; no borra."
- Frase para guardar: "Si no está en Markdown, no ha pasado."

### 11. Carga condicional
- "Esto es lo que hace que el sistema sea barato en tokens y no ruidoso."
- "Una consulta puntual solo necesita el índice; para retomar trabajo, `CONTEXTO_ACTIVO` y las
  decisiones vigentes; para auditar, los scripts. No se lee todo por defecto."

### 12–13. Motor determinista (I y II)
- Idea clave: "Lo repetible no se hace a ojo: Python puro, sin dependencias."
- Elige 3 piezas y explica qué te ahorran:
  - `check_sistema.py`: "un diagnóstico en 8 categorías en un comando".
  - `find_broken.py`: "enlaces, adjuntos y anclas, también en Windows".
  - `buscar.py` / `vaultgraph`: "búsqueda FTS5 y grafo local; impacto antes de renombrar".
- "Esto es lo que impide que el vault se degrade con el tiempo."

### 14. Multi-harness
- "El mismo contrato funciona en OpenCode, Antigravity/T3 Code y Claude Code."
- "`agentes.json` es la fuente única: `model: null` por defecto para no imponer proveedor; tú
  rellenas tus modelos y `sync_agentes.py` los propaga."
- "Las claves API nunca entran en el repo: viven en la configuración global."

### 15. Agentes: quién hace qué
- "El orquestador `obsidian` no escribe notas de dominio: enruta, delega, teje relaciones y
  escribe lo transversal."
- "Cada `vault-*` solo puede escribir en su carpeta y no puede re-orquestar (`task: deny`)."
- "`vault-crear` hace el ritual de alta; `harness-auditor` solo lee y contrasta;
  `harness-expert` es el técnico multi-harness."

### 16. Skills principales
- "Las skills son manuales de procedimiento; se cargan cuando tocan, no todas siempre."
- Destaca tres: `onboarding-profesor` (`/start`, 8 hitos con checklist), `harness-sistema`
  (mapa en 4 capas y mejora continua) y `harness-proactive` ("guarda esto": lo hace todo sin jerga).
- Menciona `degradar-concepto`: cuando alguien se atasca con un concepto, se baja al suelo en
  el chat y se destila a nota atómica (el chat enseña, el vault conserva).
- "El catálogo completo está en `.opencode/skills/CATALOGO.md`."

### 17. Guardas y seguridad
- "Las prohibiciones no dependen de que el modelo obedezca."
- "Secretos bloqueados, nada de escribir por shell, no `git init` en un vault, no
  `push --force`, y borrar pide confirmación."
- "`guard_pre_tool.py` y el plugin `obsidian-guard` son deterministas; si Python falla, el
  fallback cierra en vez de abrir."

### 18. Qué trae la v2 (y lo que viene)
- Resume en 4 bullets lo ya visto.
- "Lo que viene son packs opcionales para no cargar el arranque: tablero visual, evaluación de
  memoria, multi-máquina, cabina T3… y lo que el uso real vaya validando."

### 19. Demo: arranque desde cero
- Di la verdad del directo: "Esto está recién clonado; vamos a hacer el onboarding de cero."
- Muestra rápido la raíz en Obsidian y `python .opencode/scripts/check_sistema.py` en verde.
- Di al agente: **"quiero empezar"**.
- Sigue el onboarding real (skill `onboarding-profesor` / `/start`):
  1. Modelos en `agentes.json` (puedes dejar `null` o asignar un rol).
  2. Te pregunta qué quieres organizar; responde con un dominio cualquiera (p. ej. "estudio").
  3. Renombra `ejemplo/` a tu primer vault real; muestra los 4 ficheros.
  4. Crea la primera nota v3.0 (con `nota.py`) y mira el frontmatter.
  5. Rellena la casilla 1 de `CONTEXTO_ACTIVO.md` y la primera entrada de `memory.md`.
  6. `python .opencode/scripts/check_sistema.py` → 8/8 en verde.
- Extra opcional: escribe una línea en `CAPTURA.md`, pide "ordena la captura" y enseña cómo
  el agente la enruta.
- **No** muestres claves ni datos personales; si usas un modelo real, que no aparezca el coste.

### 20. Cierre
- Repite las tres frases del cierre y deja el repo en pantalla.
- "¿Lo probamos?" → llamado a la acción: clonar, decir "quiero empezar" y contarme qué tal.

---

## Después de grabar

- [ ] Cierra la demo sin subir el clon de prueba; si quieres conservarlo, sácalo de la carpeta
      de grabaciones.
- [ ] Si descubres algo que mejorar durante la demo, anótalo en `TODO.md` (raíz) o en una nota,
      no en `CAPTURA.md`.
- [ ] Si el onboarding se atasca en un paso, guarda el momento: es la mejor info para pulir la
      skill `onboarding-profesor` o `create-vault`.
