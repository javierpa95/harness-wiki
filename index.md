---
updated: 2026-09-19
tags: [meta, orientacion, raiz]
---
# 📂 Mi cerebro — raíz

**Empieza por aquí si eres un agente o si te has perdido.**

Esta carpeta **es tu vault de Obsidian**: el contenedor. Dentro hay **un vault por contexto**
(dominio de conocimiento). Los ficheros de esta raíz (`index.md`, `memory.md`) son el
**harness compartido**: orientan y enrutan, no guardan el conocimiento.

> ⚠️ El conocimiento vive **dentro de cada vault**, nunca aquí. Ver [Regla de oro](#-regla-de-oro-dónde-escribo-cada-cosa).

## 🚀 ¿Primera vez aquí? (onboarding)

Esta plantilla viene con un vault de arranque (`ejemplo/`) pensado para **convertirse en tu
primer vault**. Si eres el humano nuevo aquí, dile al agente **"quiero empezar"** y déjate
grillar: te preguntará *qué quieres organizar*, propondrá nombre, y **renombrará `ejemplo/`**
a tu primer vault de verdad (carpeta, subagente, índices y registros).

> **Agentes:** si `ejemplo/` aún existe y el usuario arranca por primera vez, OFRECE el grilling
> antes que nada. Guion de preguntas: skill `harness-guide` → *Primer uso*. Mecánica del
> renombrado: skill `create-vault` → *Modo renombrar*.

## 🗂️ Los vaults

<!-- Añade una fila por cada vault que crees con la skill `create-vault`. -->

| Vault | Tipo | Qué es | Su harness |
|-------|------|--------|------------|
| **`ejemplo/`** | 📗 Aprendizaje | Vault **de arranque**: en el primer uso se renombra a tu primer vault real (onboarding). | `AGENTS.md` · `index.md` · `log.md` |

**La diferencia en una frase:** `ejemplo/` se renombra a tu primer vault en el onboarding; los
siguientes se añaden con `/vault crear <nombre> <para qué>`.

### Puertas de entrada rápidas

- **🚀 Primera vez** → di al agente *"quiero empezar"*: te preguntará qué quieres organizar y renombrará `ejemplo/` a tu primer vault.

- **🤖 ¿Cómo orquesto esto con agentes?** → `.opencode/` (agente `obsidian` + un `vault-*` por vault). Guía: skill `harness-guide`; tocar config: skill `harness-config`.
- **🤔 ¿Cómo funciona esto? Explícamelo** → duda puntual: skill `harness-profesor`; tour completo: `harness-guide`; config técnica: agente `opencode-expert`.
- **➕ ¿Cómo creo un vault nuevo?** → pide *"crea un vault para X"* o usa `/vault crear <nombre> <para qué>`; ejecuta la skill `create-vault`.
- **📥 ¿Vaciar la cabeza?** → todo al [`CAPTURA.md`](CAPTURA.md) de la raíz, sin pensar dónde va; cuando quieras, *"ordena la captura"* y el agente enruta cada cosa a su vault.

## 🎯 Regla de oro: dónde escribo cada cosa

| Si es... | Va a... |
|----------|---------|
| Conocimiento de un **dominio concreto** (un tema que profundizas) | Su vault de dominio (`<vault>/`), y actualiza su `index.md` y `log.md` |
| Una **relación, paralelo o contradicción** entre dos vaults | `relaciones.md` (lo escribe solo el orquestador `obsidian`; el conocimiento sigue en su vault) |
| Una decisión **transversal** o un acuerdo de cómo trabajamos | [`memory.md`](memory.md) (aquí, en la raíz) |
| El **YAML de una nota** (tipo, estado, campos) | Lee los valores cerrados de [`config.json`](config.json); valida con `.opencode/scripts/check_schema.py` |
| Un **secreto** (token, clave, password) | **NUNCA aquí.** Puntero a dónde vive, jamás el valor |
| Algo **efímero** (una captura rápida sin clasificar) | [`CAPTURA.md`](CAPTURA.md) — la bandeja única; luego dile al agente *"ordena la captura"* y lo enruta a su vault |

> ⚠️ **La raíz no guarda conocimiento.** Si dudas entre dos sitios, decide esta tabla. Si sigue
> siendo ambiguo, **pregunta** antes de escribir.

## 📋 Estado del harness

- [x] `index.md` — este fichero (orientación de la raíz)
- [x] `AGENTS.md` — contrato de los agentes
- [x] `memory.md` — registro transversal
- [x] `.opencode/` — harness de agentes: orquestador `obsidian` + `opencode-expert`, subagentes
      `vault-*`, `vault-crear`, `harness-auditor`; skills y comandos
- [x] `config.json` + `.opencode/scripts/` — YAML de notas con valores cerrados y validación
      determinista (`check_schema.py`)
- [x] `CAPTURA.md` — bandeja de entrada única del humano (GTD mínimo: él descarga, el agente ordena)
- [ ] Añade tus vaults de dominio (skill `create-vault`)
- [ ] `relaciones.md` — se crea la primera vez que el orquestador teje una conexión entre vaults
