# Onboarding de primer uso — guion completo

Cuándo: `ejemplo/` todavía existe y el humano dice **"quiero empezar"** (o pide arrancar).
Objetivo: cerrar con su primer vault real, el entorno verificado, una primera nota y el estado
del setup registrado en `memory.md`. Máximo ~10 minutos, una pregunta cada vez, cero jerga.

## Paso 0 — Contexto en 30 segundos

Tres frases, nada más:

1. Esta carpeta es un **vault de Obsidian**: tú lo lees y lo ves (grafo, enlaces, propiedades).
2. Yo soy la **capa de agentes** que mantiene el orden: escribe, valida y commitea.
3. La raíz enruta; cada vault guarda un dominio. Ya tiene un vault de muestra que ahora
   vamos a convertir en el tuyo.

Y una regla que enseña en cuanto acaba el alta: **`CAPTURA.md` (raíz) es su archivo
principal** — todo lo suelto va ahí primero, sin pensar dónde va, y tú lo ordenas después
cuando diga *"ordena la captura"*. Así no se le llena el vault de notas sueltas en mil sitios.

## Paso 1 — Grilling (una pregunta cada vez, esperando respuesta)

1. **¿Qué quieres organizar o aprender primero?** — el dominio de su primer vault. Si duda,
   2-3 ejemplos concretos y pregunta de nuevo.
2. **Nombre corto** para la carpeta — propón tú un slug en minúsculas (p. ej. "trabajo" →
   `trabajo/`) y pide confirmación.
3. **¿Empiezas de cero o trae notas de otro sitio?** — si trae, apunta el traspaso como
   pendiente; no lo mezcles con el alta.

## Paso 2 — Renombrar `ejemplo/`

Ejecuta la skill `create-vault` en su **modo renombrar**: convierte `ejemplo/` en `<nombre>/`
(carpeta, subagente `vault-<slug>`, índices y registros). Si el usuario YA tiene vaults, no hay
onboarding: `create-vault` normal.

## Paso 3 — Chequeo de entorno (Obsidian CLI)

El CLI oficial de Obsidian (`obsidian`) permite a los agentes leer, crear y buscar notas en la
app abierta. No es obligatorio, pero desbloquea bastante.

1. Prueba: `obsidian help`.
2. **Si responde** → ✅ CLI listo. Muestra una cosa útil en vivo (`obsidian search` o similar).
3. **Si falla** → explica en lenguaje humano qué hacer:
   - Abre esta carpeta como vault en **Obsidian** (*Abrir carpeta como vault*).
   - Habilita el CLI en los ajustes de Obsidian (docs: `https://help.obsidian.md/cli`).
   - Cuando diga "listo", vuelve a probar.
4. **No bloquees**: si no lo quiere o falla, queda 🔲 en el checklist y se sigue. Git igual
   (opcional): `git --version`.

## Paso 4 — Primera nota real

En su vault nuevo, crea su primera nota en **modo proactivo** (skill `harness-proactive`):
frontmatter según `config.json`, wikilinks, `index.md` y `log.md` del vault actualizados,
validadores (`check_schema.py`) y commit.

Si aún no sabe qué anotar: crea `Bienvenida a <nombre>.md` con enlaces a su `index.md` y
3 ejemplos de peticiones que puede hacerle al agente. Si sabe: su nota real, ya útil.

## Paso 5 — Checklist de completado (primera entrada de `memory.md`)

El orquestador escribe la **primera entrada** del registro (append-only, formato del
contrato):

```
## [AAAA-MM-DD] onboarding | setup inicial
- Vault creado: <nombre>/ ✅
- Obsidian CLI: ✅ | 🔲 (qué falta: instalar / habilitar / abrir vault)
- Primera nota: <fichero> ✅
- Git: ✅ | 🔲
- Pendiente: <traspaso de notas, CLI, etc.>
```

Esa entrada es el **estado del setup**: las sesiones futuras la leen para saber qué falta.
Completar un pendiente después = tacharlo con una nueva entrada (nunca editar la original).

## Reglas del onboarding

- Una pregunta cada vez; nunca una batería.
- Presenta `CAPTURA.md` como EL archivo del humano: todo entra ahí primero, el agente lo
  enruta después. Nunca sugieras crear notas sueltas en la raíz — eso es la basura que el
  sistema evita.
- Lo que falle NO bloquea: 🔲 y se sigue. Nada debe impedir tener su vault y su primera nota.
- Cero jerga de harness: "lo dejé en tu vault", no "delegué en el subagente".
- Al terminar, muestra la nota en Obsidian (si el CLI funciona: `obsidian read` o abre el
  fichero) y di en una frase qué puede pedirle al agente a partir de ahora.
