# Último modelo seleccionado de forma nativa — versión en cualificación

Esta corrección del fork es independiente del [PR #1929](https://github.com/Adulari/forge/pull/1929) original, limitado a los selectores adaptativos de modelos y skills.

## Comportamiento

Después de instalar un candidato validado, selecciona el modelo una vez mediante `/model` en la TUI (o `/model proveedor::modelo`). Las sesiones locales nuevas de `forge chat` y `forge run`, incluidas las iniciadas por ACP con UUID, leen la preferencia persistente de la misma base SQLite habitual. `/new` toma la preferencia vigente. Las sesiones reanudadas conservan su pin histórico, incluso Mesh; `--model` modifica solo la sesión, no la preferencia global. Elegir Mesh explícitamente se recuerda. Los cambios automáticos, el fallback, los cambios exclusivos del SDK y los pins de subagentes no modifican la preferencia global.

La tabla aditiva distingue Unset, Mesh y Pinned, con revisión monotónica. Una instalación existente comienza en Unset hasta confirmar una selección explícita: no se deduce una preferencia del historial de enrutamiento. El cambio manual confirma conjuntamente el pin y la preferencia después del permiso del hook previo. La tabla no guarda claves API.

## Cualificación y distribución

- Defecto reproducido: [47699894780](https://github.com/Trochez/forge/actions/runs/47699894780).
- Primer candidato Windows exitoso: [47709717993](https://github.com/Trochez/forge/actions/runs/47709717993), commit `5db31b8ea847257f4b47da161d7d173e4aa20e91`. ZIP verificado independientemente: 53/53 comprobaciones offline; SHA-256 del ejecutable `bfd2cd412b221a70336d689f6111b977f55a67914e30c51c2668574e55e0ac6f`.
- Los commits posteriores amplían las pruebas de selección manual, reset, enrutamiento y selectores. Consulta el workflow del HEAD exacto y sus artefactos: el éxito anterior no certifica commits nuevos.
- El harness de pruebas unitarias del binario contiene errores Unix ajenos a la corrección en Windows. Linux ejecuta las pruebas del resolver y hooks; Windows ejecuta las pruebas de almacenamiento/selectores y de procesos del ejecutable release con `--mock`. No certifican disponibilidad real de proveedores.

La distribución prevista es mediante compilación hospedada; no necesitas Rust ni compilar en el PC. No instales hasta verificar pruebas del commit exacto, SHA-256, procedencia y reconciliación con la versión local existente. La aceptación real con OmniRoute y ACP sigue siendo un gate independiente controlado por el operador.

## Instalación controlada y rollback

En un disco saludable, descarga el artefacto final cualificado, compara `SHA256SUMS.txt` con `Get-FileHash -Algorithm SHA256` y comprueba commit y versión. Detén sesiones y jobs que utilicen Forge, sin afectar trabajos ajenos. Conserva un respaldo verificado del ejecutable anterior y una copia consistente de SQLite (incluido el estado WAL cuando corresponda); no trates una copia en caliente como un respaldo consistente. Sustituye solo el ejecutable, no configuración, keyring, skills, base de datos ni ACP. Selecciona el modelo una vez en la TUI nueva. Comprueba una ejecución CLI nueva y dos jobs ACP nuevos con UUID diferentes, compara el `modelUsage` real con el modelo solicitado y verifica que una sesión reanudada mantenga su pin previo. Usa un proveedor permitido y disponible, sin lanzar cargas de pago o producción para demostrar el enrutamiento. Reinicia el proceso y repite la prueba; el reinicio completo del PC queda bajo control del operador.

Si falla, detén el candidato y restaura el ejecutable anterior verificado. La tabla de preferencia es aditiva y no aumenta la versión del esquema, de modo que el binario previo debería ignorarla. Conserva el respaldo y verifica rollback antes de declarar éxito. No elimines ni sobrescribas el historial. Si el disco no es fiable o no hay respaldo seguro, aplaza la instalación.

## Gate de release actual

Solo candidato. Pendientes: reconciliación final del código, cualificación hospedada del último commit, aceptación real OmniRoute/ACP y sustitución autorizada por el operador. No publicar como release estable upstream.
