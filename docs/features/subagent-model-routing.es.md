# Enrutamiento multimodelo de subagentes (Forge)

## Modelo explícito y persistencia

Cada solicitud de `spawn_agents` puede establecer `model` como identificador
completo `proveedor::modelo`. Este valor prevalece sobre el modelo del tipo de
agente y sobre el heredado del director. La ruta explícita elimina la cadena
de fallback entre modelos; sin `model` sigue funcionando Mesh.

Al crear el subagente, Forge persiste el modelo fijado en la **sesión hija**.
`send_to_agent` restaura esa asignación durante las continuaciones, incluso
si el director cambió de modelo. No modifica la preferencia global ni el
modelo de sesión del director.

## Evidencia de una delegación bloqueante

La respuesta de `spawn_agents` incluye:

- `session_id`: identificador estable de la sesión hija.
- `routed_model`: modelo seleccionado inicialmente por Forge.
- `provider_request_model`: último identificador de modelo enviado a la
  API del proveedor y persistido en un mensaje del asistente; se reporta
  `NOT_OBSERVED` si no hay respuesta almacenada.
- `started_at_unix_ms` y `finished_at_unix_ms`: sellos temporales
  individuales que delimitan la ejecución tras obtener los permisos de
  concurrencia; permiten comprobar superposición real.

**Importante:** estos campos no demuestran qué modelo resolvió finalmente
una pasarela externa como OmniRoute/MartLLM. Se necesita evidencia
independiente de la pasarela para certificar el modelo servido. Tampoco se
debe confiar en la autoidentificación de un LLM.

`list_subagents` muestra únicamente subagentes desacoplados (`detached`).
Los bloqueantes aparecen en la respuesta de `spawn_agents` y se pueden
direccionar mediante el prefijo de su identificador de sesión.

## Estado

Las pruebas de regresión del código comprueban aislamiento, persistencia,
restauración y formato de la evidencia. Las pruebas CI y la compilación
Windows deben aprobarse antes de integrar los cambios en `main`.
La inferencia real con modelos distintos y la corroboración del modelo
servido por OmniRoute requieren pruebas adicionales.
