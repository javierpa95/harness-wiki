---
updated: 2026-09-15
tags: [meta, orientacion, raiz]
---
# 📂 Mi cerebro — raíz

**Empieza por aquí si eres un agente o si te has perdido.**

Esta carpeta **es tu vault de Obsidian**: el contenedor. Dentro hay **un vault por contexto**
(dominio de conocimiento). Los ficheros de esta raíz (`index.md`, `memory.md`) son el
**harness compartido**: orientan y enrutan, no guardan el conocimiento.

> ⚠️ El conocimiento vive **dentro de cada vault**, nunca aquí. Ver [Regla de oro](#-regla-de-oro-dónde-escribo-cada-cosa).

## 🗂️ Los vaults

<!-- Añade una fila por cada vault que crees con la skill `create-vault`. -->

| Vault | Tipo | Qué es | Su harness |
|-------|------|--------|------------|
| **`ejemplo/`** | 📗 Aprendizaje | Vault de muestra: sirve de patrón y de prueba. Bórralo cuando tengas los tuyos. | `AGENTS.md` · `index.md` · `log.md` |

**La diferencia en una frase:** `ejemplo/` demuestra el patrón; tú añades los tuyos con
`/vault crear <nombre> <para qué>`.

### Puertas de entrada rápidas

- **🤖 ¿Cómo orquesto esto con agentes?** → `.opencode/` (agente `obsidian` + un `vault-*` por vault). Guía: skill `harness-guide`; tocar config: skill `harness-config`.
- **🤔 ¿Cómo funciona esto? Explícamelo** → pregúntale al agente `opencode-expert`, o carga la skill `harness-guide`.
- **➕ ¿Cómo creo un vault nuevo?** → pide *"crea un vault para X"* o usa `/vault crear <nombre> <para qué>`; ejecuta la skill `create-vault`.

## 🎯 Regla de oro: dónde escribo cada cosa

| Si es... | Va a... |
|----------|---------|
| Conocimiento de un **dominio concreto** (un tema que profundizas) | Su vault de dominio (`<vault>/`), y actualiza su `index.md` y `log.md` |
| Una **relación, paralelo o contradicción** entre dos vaults | `relaciones.md` (lo escribe solo el orquestador `obsidian`; el conocimiento sigue en su vault) |
| Una decisión **transversal** o un acuerdo de cómo trabajamos | [`memory.md`](memory.md) (aquí, en la raíz) |
| Un **secreto** (token, clave, password) | **NUNCA aquí.** Puntero a dónde vive, jamás el valor |
| Algo **efímero** (una captura rápida sin clasificar) | Una nota de bandeja que revises pronto; luego se enruta a su vault |

> ⚠️ **La raíz no guarda conocimiento.** Si dudas entre dos sitios, decide esta tabla. Si sigue
> siendo ambiguo, **pregunta** antes de escribir.

## 📋 Estado del harness

- [x] `index.md` — este fichero (orientación de la raíz)
- [x] `AGENTS.md` — contrato de los agentes
- [x] `memory.md` — registro transversal
- [x] `.opencode/` — harness de agentes: orquestador `obsidian` + `opencode-expert`, subagentes
      `vault-*`, `vault-crear`, `harness-auditor`; skills y comandos
- [ ] Añade tus vaults de dominio (skill `create-vault`)
- [ ] `relaciones.md` — se crea la primera vez que el orquestador teje una conexión entre vaults
