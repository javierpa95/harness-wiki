# Guion de arranque (primera vez)

Se usa cuando no hay `.opencode/progreso-aprendizaje.md` y existe `ejemplo/` (o `agentes.json`
tiene todos los roles con `model: null`). Objetivo: calibrar, revisar `agentes.json`, crear el
primer vault real y dejar el checklist iniciado en **< 10 minutos**, haciendo **una pregunta
cada vez**.

## 1. Calibración (una sola pregunta)

> «Para enseñarte al nivel justo: ¿has usado antes Obsidian o agentes de terminal, o empezamos
> desde cero?»

- `cero` → analogías, cero siglas, frases cortas.
- `intermedio` → directo al grano, nombres de ficheros cuando aporten.
- `técnico` → ficheros reales, multi-harness, permisos y scripts sin rodeos.

## 2. Revisar modelos en `agentes.json` (opcional, sin imponer proveedor)

`agentes.json` trae `"model": null` en los 5 roles (`orquestador`, `vault`, `ejecutor`,
`auditor`, `harness`) para heredar el modelo por defecto de tu harness.

1. Pregunta:
   > «¿Quieres dejar `agentes.json` en `null` (usar el modelo por defecto de tu harness) o
   > prefieres asignar modelos concretos por rol?»
2. Si quiere asignarlos:
   - Pide el identificador `"proveedor/modelo"` por rol (nunca metas claves API en el repo:
     viven en la config global de cada harness).
   - Edita `agentes.json`, ejecuta `python -B .opencode/scripts/sync_agentes.py` y verifica con
     `--check`.
3. Si prefiere dejarlo en `null`: perfecto, continúa sin bloquear.

## 3. Grilling del primer vault (una pregunta por turno)

1. **¿Qué dominio o tema quieres organizar primero?** (trabajo, estudios, lecturas, proyectos…).
2. **Nombre corto de carpeta (slug en minúsculas y sin espacios):** propón uno limpio y confirma.
3. **¿Empiezas de cero o traerás notas existentes?** (si traerá notas, anótalo como tarea en
   `<nombre>/TODO.md`, no lo mezcles con el alta inicial).

Antes de crear nada, comprueba en `index.md` raíz que no duplica un vault existente.

## 4. Renombrar `ejemplo/` (sin improvisar)

Ejecuta la skill **`create-vault`** en su **modo renombrar**:
1. Renombra `ejemplo/` → `<nombre>/`.
2. Actualiza las referencias vivas (`index.md` raíz, `config.json -> vaults`,
   `<nombre>/AGENTS.md`, `<nombre>/index.md`, `<nombre>/TODO.md`; en `<nombre>/log.md` añade una
   línea nueva sin reescribir el pasado).
3. Renombra `.opencode/agents/vault-ejemplo.md` → `.opencode/agents/vault-<slug>.md` con sus
   3 variantes de `permission.edit` (POSIX y Windows `\`) y `task: deny`.
4. Si configuraste modelos en el paso 2, vuelve a ejecutar `sync_agentes.py --check`.
5. Si OpenCode no recarga automáticamente el agente nuevo, usa `/reload` (o reinicia si tu
   versión no recarga agentes en caliente).

## 5. Chequeo de entorno (no bloqueante)

Ejecuta `python -B .opencode/scripts/gate.py` (o `check_sistema.py`) y comprueba en silencio:
- Python 3.10+ y scripts deterministas en verde.
- Git (`git --version`, opcional).
- Obsidian CLI (`obsidian help`, opcional — la plantilla funciona sin él).

No instales nada sin permiso.

## 6. Cerrar el arranque

1. Crea `.opencode/progreso-aprendizaje.md` con nivel, fechas y el hito 2 marcado (y el 1 si
   comprobaste que entendió el mapa mental en la práctica).
2. Si eres el orquestador, actualiza los dos bloques de `memory.md` (regla en
   `.opencode/rules/memoria.md`):
   - En `## Decisiones vigentes`: 1–2 líneas concisas (idioma, primer vault `<nombre>/`,
     harness/modelo).
   - En `## Registro` (append-only):
     `- [YYYY-MM-DD] harness | Onboarding completado: vault <nombre>/ creado desde ejemplo/, agentes.json revisado.`
3. Marca la tarea de onboarding en `TODO.md` si corresponde (`todo.py --done onboarding`).
4. Muestra `Progreso: N/8 esenciales` y pregunta: «¿Seguimos con el #3 (tu bandeja
   `CAPTURA.md` y el foco en `CONTEXTO_ACTIVO.md`) o lo dejamos aquí por hoy?».
