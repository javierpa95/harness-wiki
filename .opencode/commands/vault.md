---
description: Fuerza el enrutamiento de una tarea a un vault concreto (con su subagente).
---
Trabaja la siguiente petición DELEGANDO en el subagente del vault indicado, sin dudas de enrutamiento:

- Vault: `$1`
- Tarea: el resto del mensaje (si no hay tarea, pregúntala).

Pasos:

1. Lee la tabla de vaults de `index.md` (raíz) para saber qué vaults existen.
2. Si `$1` es `crear`, no delegues: sigue la skill `create-vault` (con el nombre y el propósito
   que vengan después).
3. Si `$1` no coincide con ningún vault de la tabla, **no adivines**: lista los vaults y pregunta.
4. Si coincide, lanza `@vault-$1` con la tarea. Si la tarea necesita leer otros vaults para
   contexto, lánzalos también (solo lectura) y cruza tú los resultados.

Lo transversal (decisiones, relaciones) lo escribes tú en `memory.md` / `relaciones.md`, nunca el
subagente.
