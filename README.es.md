# Forge adaptativo (fork de Adulari/forge)

[English README](README.md) · [Guía completa en español](docs/adaptive-setup.es.md) · [English setup](docs/adaptive-setup.md)

Este fork mantiene Forge 2.31.0 como base de los ajustes a los selectores de modelos y skills: más anchura, nombres completos con wrap y filas dinámicas. La rama de trabajo es `fix/adaptive-model-skill-picker`.

## Inicio rápido

1. Clona la rama y compila siguiendo la [guía de instalación](docs/adaptive-setup.es.md). No uses el instalador upstream si necesitas las correcciones.
2. Verifica `forge --version` y el PATH del usuario.
3. Conecta tu OmniRoute local:
   ```sh
   forge provider add --namespace omniroute --base-url http://localhost:20128/v1 --api-key-env OMNIROUTE_API_KEY --label OmniRoute
   forge auth omniroute
   forge models
   ```
   Ajusta endpoint y revisa si ya existe el proveedor; no publiques claves.
4. Importa skills revisadas con `forge skill import <bundle> --scope user` y comprueba `forge commands`.
5. Para YOLO opt-in, `forge chat --mode bypass` o `permission_mode = "bypass"` en config.toml de usuario. **Omite las confirmaciones de herramientas; solo en entornos confiables.**
6. Para iniciar una sesión nueva restaurando el último pin, instala el auxiliar de lectura SQLite y el perfil persistente siguiendo la [sección 6](docs/adaptive-setup.es.md#6-restaurar-último-modelo-en-una-conversación-nueva). Windows usa AppData/Roaming, no LocalAppData. No es una característica nativa nueva.

## Estado de validación

En el PC original se verificó el binario Windows, PATH, autenticación de OmniRoute (1.555 modelos descubiertos, 1.567 en total) y 140 skills aceptadas. Los números varían según el equipo y catálogo. No se certifica un build limpio Windows/macOS/Linux, todas las inferencias, la ejecución de todas las skills ni la restauración después del reinicio. Consulta los bloqueos y pruebas de aceptación de la guía.

Para el resto de funcionalidades, arquitectura, licencia y referencia CLI consulta el [README original en inglés](README.md).


### Fork model selection / Selección de modelo del fork

[Selección nativa de modelo: cualificación, instalación y rollback](docs/native-model-selection.es.md)
