# Onboarding de primer uso — guion completo (v2)

**Cuándo se activa:** existe `ejemplo/` o `agentes.json` tiene sus roles con `model: null`, o el
humano dice **"quiero empezar"**.
**Objetivo:** dejar configurado `agentes.json`, renombrar `ejemplo/` a su primer vault real (con
`TODO.md` y YAML v3.0), crear una primera nota validada y registrar el estado inicial en
`memory.md` en **< 10 minutos**, haciendo **una pregunta cada vez** y sin jerga.

---

## Paso 0 — Contexto en 30 segundos

Tres ideas claras:
1. Esta carpeta es tu **vault de Obsidian** (Markdown plano en tu disco, sin nube).
2. La **raíz enruta y coordina** (`index.md`, `CONTEXTO_ACTIVO.md`, `TODO.md`, `memory.md`); tus
   notas viven **dentro de cada vault de dominio**.
3. Tu punto de entrada diario es **`CAPTURA.md`**: todo lo suelto de tu cabeza entra ahí y luego
   pides *"ordena la captura"*. (Los agentes nunca ensuciarán `CAPTURA.md` con tareas técnicas.)

---

## Paso 1 — Configurar modelos en `agentes.json` (opcional, sin imponer proveedor)

Comprueba `agentes.json`: viene con `"model": null` en los 5 roles (`orquestador`, `vault`,
`ejecutor`, `auditor`, `harness`) para no atarte a ningún proveedor.

1. Pregunta al humano:
   > *"¿Quieres usar por ahora el modelo por defecto de tu harness (dejando `agentes.json` en `null`) o prefieres asignar modelos concretos por rol?"*
2. Si quiere asignar modelos:
   - Pide el identificador `"proveedor/modelo"` para `orquestador` y (opcional) para los roles más
     ligeros (`vault`, `ejecutor`, `auditor`, `harness`).
   - Edita `agentes.json` (nunca metas claves API aquí: viven en la configuración global del
     harness).
   - Ejecuta `python .opencode/scripts/sync_agentes.py` y verifica con `--check`.
3. Si prefiere dejarlo en `null` por ahora: perfecto, sigue al Paso 2 sin bloquear.

---

## Paso 2 — Grilling corto (una pregunta cada vez)

1. **¿Qué dominio o tema quieres organizar primero?** (ej. trabajo, estudios, lecturas, proyectos).
2. **Nombre corto de carpeta (slug en minúsculas):** propón uno limpio (ej. `estudio/`) y confirma.
3. **¿Empiezas de cero o traerás notas existentes?** (si traerá notas, anótalo como tarea en
   `<nombre>/TODO.md`, no lo mezcles con el alta inicial).

---

## Paso 3 — Renombrar `ejemplo/` a `<nombre>/`

Ejecuta la skill **`create-vault`** en su **Modo renombrar**:
1. Renombra la carpeta `ejemplo/` → `<nombre>/`.
2. Actualiza las referencias vivas (`index.md` raíz, `config.json -> vaults`, `<nombre>/AGENTS.md`,
   `<nombre>/index.md`, `<nombre>/TODO.md`; en `<nombre>/log.md` añade una entrada nueva sin
   reescribir el pasado).
3. Renombra `.opencode/agents/vault-ejemplo.md` → `.opencode/agents/vault-<slug>.md` y actualiza
   sus 3 variantes de `permission.edit` (incluyendo la de Windows `\`).
4. Si el usuario configuró modelos en el Paso 1, vuelve a ejecutar
   `python .opencode/scripts/sync_agentes.py --check`.

---

## Paso 4 — Chequeo rápido de entorno (nada bloquea)

Ejecuta `python .opencode/scripts/check_sistema.py` y comprueba de forma silenciosa:
- Python y scripts deterministas (`check_sistema.py` en verde).
- Git (`git --version`, opcional).
- Obsidian CLI (`obsidian help`, opcional — si no está habilitado, solo queda anotado).

---

## Paso 5 — Primera nota real (YAML v3.0) y foco inicial

1. Crea su primera nota en `<nombre>/` con `nota.py crear` (o herramientas de edición siguiendo
   `config.json` v3.0: `tipo` + `created` obligatorios, `madurez: semilla` si es `zettel`).
   - Si ya tiene un tema real → créala directamente.
   - Si no sabe aún → crea `bienvenida.md` con enlace a `[[index]]` y 3 ejemplos de uso.
2. Actualiza `<nombre>/index.md` y `<nombre>/log.md`.
3. Rellena la **Casilla 1** de `CONTEXTO_ACTIVO.md` con su primer objetivo (si quiere) y marca
   como completada la tarea de onboarding en `TODO.md` (`todo.py --done onboarding`).
4. Valida con:
   ```bash
   python .opencode/scripts/check_schema.py --all
   python .opencode/scripts/check_sistema.py
   ```

---

## Paso 6 — Primera entrada en `memory.md`

Actualiza los dos bloques de `memory.md` (regla en `.opencode/rules/memoria.md`):

- En **`## Decisiones vigentes`**: añade 1–2 líneas concisas (idioma, primer vault `<nombre>/`,
  modelo/harness elegido).
- En **`## Registro`** (append-only):
  ```markdown
  - [YYYY-MM-DD] harness | Onboarding completado: vault `<nombre>/` creado (renombrado desde `ejemplo/`), `agentes.json` revisado, primera nota validada con esquema v3.0.
  ```

Cierra recordando al humano (en una frase sin jerga): si tocaste `.opencode/` en OpenCode,
reinicia la app; a partir de ahora, todo lo suelto entra en `CAPTURA.md`.
