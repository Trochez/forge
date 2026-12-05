# Forge adaptativo — instalación y sesiones persistentes

[English](adaptive-setup.md) · [README en español](../README.es.md) · [README original](../README.md)

## 1. Alcance del fork

Utiliza la rama `fix/adaptive-model-skill-picker` de [Trochez/forge](https://github.com/Trochez/forge), no ForgeCode ni el binario upstream. Commit de las correcciones: `2175ba9f2383cccc386b7a023a867bf8346747f1` (base Forge 2.31.0). Los selectores de modelos y skills amplían el espacio y muestran nombres largos en varias líneas, con filas de altura variable y navegación/scroll adaptados. Esta actualización de documentación no cambia el código Rust.

## 2. Instalación en un PC nuevo

Instala Git, Rust mediante rustup (usa el toolchain del repositorio), Python 3 para el lanzador opcional y dependencias nativas. En Windows usa Developer PowerShell/Command Prompt x64 de Visual Studio con C++ Build Tools, Windows SDK y LLVM/libclang; si bindgen no encuentra la DLL, define LIBCLANG_PATH al directorio que contiene libclang.dll. En macOS instala Xcode Command Line Tools y LLVM si hace falta; en Linux instala compilador C/C++, linker, pkg-config y libclang de la distribución.

```sh
git clone --branch fix/adaptive-model-skill-picker https://github.com/Trochez/forge.git
cd forge
git rev-parse HEAD
rustup show
cargo fmt --all -- --check
cargo clippy --locked --all-targets --all-features
```

Detente ante errores. Para probar usa siempre una DB desechable; nunca abras la base productiva con un build de desarrollo. PowerShell:

```powershell
$previousDb = $env:FORGE_DB
$env:FORGE_DB = Join-Path $env:TEMP ("forge-test-" + [guid]::NewGuid() + ".db")
try {
    cargo test --locked -p forge-agent-tui
    if ($LASTEXITCODE) { throw "TUI tests failed" }
    cargo test --locked --all --all-features
    if ($LASTEXITCODE) { throw "Workspace tests failed" }
    cargo build --release --locked --bin forge
    if ($LASTEXITCODE) { throw "Build failed" }
    & .\target\release\forge.exe --version
    Get-FileHash .\target\release\forge.exe -Algorithm SHA256
} finally {
    $env:FORGE_DB = $previousDb
}
```

macOS/Linux:
```sh
FORGE_DB="$(mktemp -d)/forge.db" cargo test --locked --all --all-features
cargo build --release --locked --bin forge
./target/release/forge --version
```

No instales si fallan las verificaciones. Históricamente CI Windows falló por unit_cmp de Clippy en código upstream, los jobs macOS se cancelaron y otro intento Windows falló por falta de libclang. Posteriormente se instaló un candidato Windows con cambios locales, SHA-256 coincidente y 1.470 pruebas TUI aprobadas (2 ignoradas y 1 integración aprobada); no certifica la compilación de un clon limpio en todos los sistemas. No se afirma que exista una release multiplataforma certificada.

Cierra procesos activos de Forge, respalda el binario/configuración/PATH anteriores. Tras compilar con éxito, instala en un directorio fijo. Ejemplo Windows portable por usuario (en el PC original se usó D:\aiclis\forge):

```powershell
$dest = Join-Path $HOME 'bin\forge'
New-Item -ItemType Directory -Path $dest -Force | Out-Null
$bin = Join-Path $dest 'forge.exe'
if (Test-Path $bin) { Copy-Item $bin "$bin.backup-$(Get-Date -Format yyyyMMddHHmmss)" }
Copy-Item .\target\release\forge.exe $bin
$old = [Environment]::GetEnvironmentVariable('Path','User')
$parts = @($old -split ';' | Where-Object { $_ -and $_.TrimEnd('\') -ine $dest.TrimEnd('\') })
[Environment]::SetEnvironmentVariable('Path', (@($dest)+$parts -join ';'), 'User')
$env:Path = "$dest;$env:Path"
Get-Command forge.exe -All
& $bin --version
```
En macOS/Linux copia el binario verificado a ~/.local/bin u otro directorio del PATH, respaldando el existente. Añade esa ruta al inicio del shell si falta. Abre otra terminal y verifica qué ejecutable se resuelve; el PATH de sistema puede tener prioridad. Evita autoactualizaciones upstream si quieres conservar las correcciones del fork.

## 3. OmniRoute

Instala e inicia OmniRoute por separado en el nuevo equipo. Sustituye el endpoint por el real (en el PC original: http://localhost:20128/v1). Revisa primero `forge provider list` y respalda config.toml; no reemplaces un proveedor existente con otra configuración sin revisarla.

```sh
forge provider add --namespace omniroute --base-url http://localhost:20128/v1 --api-key-env OMNIROUTE_API_KEY --label OmniRoute
forge auth omniroute
forge auth omniroute --list
forge models
```

Introduce la clave localmente; no la publiques ni la incluyas en logs o Git. Forge la almacena en el keyring del SO o un archivo cifrado de respaldo. También admite stdin; en el PC original se utilizó un archivo local que contenía únicamente la clave, no se distribuye ni es requisito. Evita --replace salvo rotación intencional. Sin semillas --model el catálogo se descubre dinámicamente. El equipo original mostró 1.555 IDs OmniRoute y 1.567 totales; son cifras variables, incluyen modelos no conversacionales y no prueban inferencia. El proveedor personalizado aparece como paid aunque tenga aliases gratuitos. No ejecutes --probe --all sin aceptar el posible costo. Ollama no disponible y Codex error 193 son advertencias de otros proveedores, no un bloqueo de OmniRoute.

## 4. Skills de otros CLI

Prepara un bundle temporal revisado con estructura `bundle/skills/<slug>/SKILL.md` y recursos relativos. Inventaría fuentes explícitas como ~/.claude/skills, ~/.codex/skills, ~/.agents/skills y ~/.config/opencode/skills (en Windows usa el home real; OpenCode puede variar). Conserva skills privadas de proyecto en scope project. Revisa frontmatter name/description, dependencias, scripts y enlaces; descarta symlinks/reparse points, traversal, secretos, recursos ausentes y archivos inseguros. Resuelve colisiones sin sobrescribir; no copies perfiles completos, hooks, credenciales, permisos ni MCP de otros CLI. Importa solo el bundle revisado:

```sh
forge skill import /ruta/al/bundle --scope user
forge commands
```

Usa ruta absoluta entre comillas si tiene espacios. Verifica nombres y contenido; repite para confirmar que omite existentes sin duplicar. En el equipo original se importaron y descubrieron 140/140 skills aceptadas; 3 colisiones y 13 rechazos quedaron fuera. No se incluye un bundle de skills personales ni se garantiza compatibilidad de ejecución. Para migrar desde otro Forge puedes usar `forge skill export <directorio> --scope user` y luego importar el bundle revisado; también puede contener comandos y agentes.

## 5. YOLO permanente (opcional y explícito)

Para una sesión: `forge chat --mode bypass`. Alternativas: `--mode auto` solicita aprobación en acciones riesgosas, `--mode accept-edits` autoaprueba ediciones, `--mode default` modo normal. Bypass omite las confirmaciones de Forge pero no concede privilegios del SO. Evita usarlo en repositorios no confiables o con skills sin revisar.

Para elegirlo por defecto en nuevas sesiones, edita config.toml de usuario y establece en el nivel raíz, antes de las tablas y sin duplicar:

```toml
permission_mode = "bypass"
```

Conserva el resto (OmniRoute incluido). Windows: `%APPDATA%\forge\forge\config\config.toml`. macOS: `~/Library/Application Support/dev.forge.forge/config.toml`. Linux: `${XDG_CONFIG_HOME:-$HOME/.config}/forge/config.toml`. El proyecto o argumentos explícitos pueden prevalecer. Para revertir restaura permission_mode original; para una sesión normal usa `forge chat --mode default`.

## 6. Restaurar último modelo en una conversación NUEVA

Forge persiste /model por sesión, no globalmente. `forge chat --continue` recupera conversación del directorio; `--continue --all-dirs` busca entre directorios. No son sesiones nuevas. El auxiliar [last_forge_model.py](../scripts/adaptive/last_forge_model.py) consulta SQLite solo lectura y obtiene el pin no vacío de la sesión principal no archivada con actividad más reciente. No representa necesariamente la última selección cronológica entre sesiones simultáneas y no recuerda un desanclado explícito si existen pins anteriores. No es una característica nativa nueva.

### Windows (PowerShell)

Desde la raíz del clon ejecuta una vez por edición de PowerShell:

```powershell
$helperDir = Join-Path ([Environment]::GetFolderPath('ApplicationData')) 'forge\adaptive'
New-Item -ItemType Directory -Path $helperDir -Force | Out-Null
Copy-Item .\scripts\adaptive\last_forge_model.py $helperDir
$profilePath = $PROFILE.CurrentUserAllHosts
New-Item -ItemType Directory -Path (Split-Path $profilePath) -Force | Out-Null
if (Test-Path $profilePath) { Copy-Item $profilePath "$profilePath.bak-$(Get-Date -Format yyyyMMddHHmmss)" }
else { New-Item -ItemType File -Path $profilePath | Out-Null }
notepad $profilePath
```

Agrega una única función al perfil global, conservando configuraciones previas de Pax u otros CLI. Elimina funciones forge antiguas o aliases que entren en conflicto en perfiles específicos del host (cargan después del global). Python 3 debe estar en PATH. Si quieres fijar exactamente el ejecutable, reemplaza Get-Command por su ruta absoluta, por ejemplo D:\aiclis\forge\forge.exe.

```powershell
function forge {
    $exe = (Get-Command forge.exe -CommandType Application -ErrorAction Stop).Source
    if ($args.Count -gt 0) { & $exe @args; return }
    $roaming = [Environment]::GetFolderPath('ApplicationData')
    $db = if ($env:FORGE_DB) { $env:FORGE_DB } else {
        Join-Path $roaming 'forge\forge\data\forge.db'
    }
    $helper = Join-Path $roaming 'forge\adaptive\last_forge_model.py'
    $model = $null
    if ((Test-Path -LiteralPath $db -PathType Leaf) -and (Test-Path -LiteralPath $helper -PathType Leaf)) {
        $py = Get-Command python.exe -CommandType Application -ErrorAction SilentlyContinue
        if ($py) {
            $result = & $py.Source -B $helper $db
            if ($LASTEXITCODE -eq 0) { $model = ("$result").Trim() }
            else { Write-Warning 'Error consultando modelo; se usara Mesh.' }
        } else { Write-Warning 'Python 3 no disponible; se usara Mesh.' }
    } else { Write-Warning "Base de datos o auxiliar ausente: $db" }
    if ($model) {
        Write-Host "[Forge] Restaurando modelo: $model"
        & $exe chat --model $model
    } else { & $exe chat }
}
```

El lanzador respeta la configuración de permisos global. Para forzar YOLO al ejecutar forge sin argumentos, añade --mode bypass en AMBAS invocaciones chat, solo si aceptas el riesgo. Guarda y recarga:

```powershell
. $PROFILE.CurrentUserAllHosts
Get-Command forge -All
Test-Path (Join-Path ([Environment]::GetFolderPath('ApplicationData')) 'forge\forge\data\forge.db')
forge
```

La ruta correcta de datos Windows utiliza Roaming, no LocalAppData ([directories ProjectDirs](https://docs.rs/directories/latest/directories/struct.ProjectDirs.html)). El perfil y auxiliar permanecen en disco después del apagado/reinicio, funcionan en cualquier ruta para el mismo usuario y edición de PowerShell si se cargan los perfiles. Repite en Windows PowerShell 5.1 y PowerShell 7 si usas ambos. No se aplica a CMD, WSL ni -NoProfile. No desactives políticas de ejecución para cargar perfiles.

### macOS/Linux (Bash o Zsh)

```sh
mkdir -p "$HOME/.local/share/forge-adaptive"
cp scripts/adaptive/last_forge_model.py "$HOME/.local/share/forge-adaptive/"
```

Agrega una vez a ~/.bashrc o ~/.zshrc (asegura que el shell de login lo carga):
```sh
forge() {
    if [ "$#" -gt 0 ]; then command forge "$@"; return; fi
    case "$(uname -s)" in
        Darwin) db="${FORGE_DB:-$HOME/Library/Application Support/dev.forge.forge/forge.db}" ;;
        *) db="${FORGE_DB:-${XDG_DATA_HOME:-$HOME/.local/share}/forge/forge.db}" ;;
    esac
    local model
    model="$(python3 -B "$HOME/.local/share/forge-adaptive/last_forge_model.py" "$db")" || model=""
    if [ -n "$model" ]; then command forge chat --model "$model"
    else command forge chat; fi
}
```

Recarga el archivo. Respeta permission_mode; añadir --mode bypass es opcional y riesgoso. No es persistencia nativa independiente del shell.

## 7. Pruebas de aceptación y reversión

Selecciona un modelo conversacional de nombre largo con /model, realiza un prompt inocuo si autorizas su costo, cierra Forge, abre terminal nueva en otro proyecto y comprueba el mensaje de restauración y modelo real. Reinicia el PC y repite. Prueba modelos y skills a 24/40/80/120 columnas, scroll, resize, flechas, Enter/Esc. Comprueba forge models y forge commands (argumentos se pasan al binario). Si no restaura, revisa Get-Command, perfil, Python, FORGE_DB, existencia de la DB y salida del auxiliar. Si el modelo ya no existe, elige otro o inicia forge.exe chat / command forge chat sin wrapper. Nunca modifiques SQLite para corregirlo. Para revertir quita función/auxiliar y restaura los respaldos; no sobrescribas una DB activa (consulta forge backup --help). En el PC original se verificaron instalación, clave, catálogo y skills, pero no se ha validado aún este lanzador tras reinicio ni en todos los SO. Faltan aceptación visual y compatibilidad integral de modelos/skills.
