# Harness-Wiki — un segundo cerebro local con OpenCode + Obsidian

Plantilla para clonar y arrancar en cinco minutos: **Obsidian como interfaz humana** y
**OpenCode como capa de agentes** que mantiene el conocimiento ordenado, escribe por ti y
teje conexiones entre temas.

Sin servidores, sin nube, sin cuentas. Todo vive en tu disco.

> **Local-first.** Este repo está pensado para funcionar en local, sin sincronización. Si más
> adelante quieres replicarlo entre dispositivos, es tu decisión; la plantilla no asume ninguna.

## ¿Qué problema resuelve?

Un vault de notas normal se convierte en un cementerio: capturas mucho, no revisas nada, y a
los seis meses tienes 400 notas que no se hablan entre sí. Esta plantilla le pone **agentes**
delante para que:

- Cada cosa vaya a su sitio sin que tú lo decidas cada vez.
- Las notas se enlacen entre sí (conexiones que tú no ves a simple vista).
- Las decisiones de "cómo trabajamos" queden registradas, no en tu cabeza.

El humano sigue al mando: **tú decides qué y por qué; el agente ejecuta el cómo.**

## Requisitos

| Herramienta | Para qué | Nota |
|---|---|---|
| [OpenCode](https://opencode.ai) | Capa de agentes | Indispensable |
| [Obsidian](https://obsidian.md) | Interfaz visual de las notas | Muy recomendable; el repo funciona sin él |
| Git | Versionado y compartir | Opcional pero recomendado |

## Arranque en 5 minutos

```bash
git clone <url-de-este-repo> mi-cerebro
cd mi-cerebro
opencode
```

1. Abre la carpeta clonada como **vault de Obsidian** (*Abrir carpeta como vault*).
2. Arranca `opencode` dentro de la carpeta.
3. Dile al agente: **"quiero empezar"**. Te hará dos o tres preguntas — *¿qué quieres organizar?*,
   *¿cómo lo llamamos?* — y convertirá el vault de ejemplo en tu primer vault de verdad:
   renombra la carpeta, su subagente, los índices y los registros. De paso verifica el entorno
   (Obsidian CLI, opcional), te deja tu primera nota escrita y registra el checklist de setup.
4. Si luego quieres otro vault: `/vault crear <nombre> <para qué>` o *"créame un vault para X"*.
5. **A partir de ahora, tu archivo principal es `CAPTURA.md`** (raíz): ideas, tareas, cualquier
   cosa suelta — todo entra ahí, sin pensar dónde va. Cuando quieras, dile al agente
   *"ordena la captura"* y enruta cada cosa a su vault. Un solo punto de entrada = cero
   basura dispersa por el vault.

## Cómo está organizado

```
mi-cerebro/                      ← esta carpeta ES tu vault de Obsidian
├── AGENTS.md                    # contrato: cómo se comportan los agentes
├── index.md                     # catálogo: qué hay y dónde (tabla de enrutamiento)
├── memory.md                    # decisiones transversales (append-only)
├── config.json                  # valores cerrados del YAML (tipos, estados, campos)
├── CAPTURA.md                   # bandeja de entrada única: el humano descarga aquí, el agente ordena
├── README.md                    # esta portada
├── .opencode/                   # el harness: agentes, skills, comandos, config
│   ├── opencode.jsonc
│   ├── agents/
│   ├── commands/
│   ├── scripts/                 # validadores deterministas (esquema, contratos, wikilinks)
│   └── skills/
└── ejemplo/                     # tu primer vault: el onboarding lo renombra (ver abajo)
    ├── AGENTS.md
    ├── index.md
    └── log.md
```

**La raíz no guarda conocimiento: enruta.** El saber vive dentro de cada vault de dominio
(`ejemplo/`, y los que tú crees). Así el agente sabe siempre dónde mirar y dónde escribir.

## Cómo funciona la orquestación

```
obsidian (agente primario — se abre con Tab)
   ├── @vault-ejemplo    → ejemplo/
   ├── @vault-<tu-vault> → <tu-vault>/
   ├── opencode-expert   → experto en OpenCode y en este vault (otro primario)
   ├── vault-crear       → alta de un vault nuevo
   └── harness-auditor   → audita que la documentación no mienta
```

- **Un orquestador + un subagente por vault.** El orquestador enruta y teje; los subagentes
  solo escriben en su carpeta (permiso duro, no convención).
- **Un subagente no re-delega.** Si una tarea cruza dos vaults, el orquestador lanza dos en
  paralelo y cruza él los resultados.
- **El conocimiento vive en su vault.** Lo transversal (decisiones, relaciones) lo escribe
  solo el orquestador.

Detalle completo en `AGENTS.md`, y la explicación para humanos en la skill `harness-guide`.

## Skills incluidas

| Skill | Qué hace |
|---|---|
| `harness-proactive` | Modo proactivo: el humano habla en lenguaje natural, el agente ejecuta de principio a fin (para quien no sabe nada de AI) |
| `harness-profesor` | Modo profesor: responde dudas de OpenCode, el harness o el repo, investigando antes de improvisar |
| `harness-memory` | El ritual de la memoria transversal: se alimenta al decidir, se lee al arrancar, se corrige sin editar el pasado |
| `harness-guide` | Onboarding: te explica todo el sistema desde cero |
| `obsidian-basics` | Las bases de Obsidian y cómo trabajar obsidian-friendly |
| `create-vault` | Ritual completo de alta de un vault nuevo |
| `harness-config` | Tocar la configuración de OpenCode sin romperla |
| `opencode-permissions` | Cómo funcionan los permisos (incluye la trampa de rutas en Windows) |
| `create-skills` | Cómo crear, mejorar y enterrar skills |
| `handoff` | Compactar una sesión larga en un traspaso |
| `obsidian-markdown` | Sintaxis de Obsidian (wikilinks, callouts, propiedades…) |
| `obsidian-bases` | Bases (vistas tipo base de datos) |
| `json-canvas` | Archivos `.canvas` (tableros visuales) |
| `obsidian-cli` | Automatizar Obsidian desde la terminal |
| `defuddle` | Extraer contenido limpio de webs |
| `zettelkasten-teoria` | Teoría del método Zettelkasten (Luhmann): notas fugaz/literatura/permanente, atomicidad, el enlace como valor — opcional, se usa si te convence |
| `llm-wiki` | La filosofía del sistema: por qué contrato + catálogo + registro por vault, y el bucle con el que crece el wiki con orden (CAPTURA → ruta → escribe → registra) |

## Personalización

- **Valores del YAML (tipos, estados, campos):** en `config.json` (raíz). El agente lo lee y
  el script `check_schema.py` valida contra él. Cambia ahí, no en las notas sueltas.
- **Modelos y proveedores:** en `~/.config/opencode/opencode.json` (global), no en este repo.
  No metas claves de API en ficheros versionados.
- **MCP servers:** en `.opencode/opencode.jsonc`, bloque `mcp` (viene comentado como ejemplo).
- **Quite lo que no use:** las skills y los comandos son archivos; borra lo que sobre.

## Filosofía (para humanos)

1. **El conocimiento vive en su vault**, no en la raíz. La raíz enruta.
2. **Una sola fuente de verdad.** Si algo se duplica, divergen en una semana.
3. **Nunca un secreto en una nota.** Punteros a dónde está la credencial, jamás el valor.
4. **Los agentes proponen; tú decides.** Las decisiones importantes no se automatizan.
5. **Un solo punto de captura.** Todo lo suelto entra por `CAPTURA.md`; el agente ayuda a
   ordenarlo después. Capturar en muchos sitios es fabricar caos.

---

## English quickstart

A local-first template that combines **Obsidian** (human interface) and **OpenCode** (agent
layer) into a second brain. Clone it, open the folder as an Obsidian vault, run `opencode`,
and ask the default `obsidian` agent *"how does this work?"*.

No cloud, no sync, no accounts — everything lives on your disk. See `AGENTS.md` for the
agent contract and the `harness-guide` skill for the full walkthrough.

## Licencia

MIT. Úsalo, modifícalo y compártelo.
