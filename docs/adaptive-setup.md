# Adaptive Forge — installation and persistent sessions

[Español](adaptive-setup.es.md) · [Fork README](../README.md) · [Upstream quickstart](quickstart.md)

## 1. What this fork changes

Use branch `fix/adaptive-model-skill-picker` of [Trochez/forge](https://github.com/Trochez/forge), not the unrelated ForgeCode CLI or upstream binary. The adaptive picker source commit is `2175ba9f2383cccc386b7a023a867bf8346747f1` (Forge 2.31.0 base). Model and skill palettes widen and wrap long names/IDs into variable-height rows. Arrow keys, selection, scroll and resize are intended to preserve the complete selection. The documentation update does not change Rust behavior.

## 2. Build and install on a new computer

Install Git, Rust via rustup (use the checked-in toolchain), Python 3 for the optional model-restoring launcher, and native build dependencies. On Windows use the x64 MSVC developer PowerShell/command prompt with C++ Build Tools, Windows SDK, LLVM/libclang (set LIBCLANG_PATH to the directory containing libclang.dll if required), and Git on PATH. On macOS install Xcode Command Line Tools and LLVM if needed; on Linux install the distro C/C++ compiler, linker, pkg-config and libclang development package.

```sh
git clone --branch fix/adaptive-model-skill-picker https://github.com/Trochez/forge.git
cd forge
git rev-parse HEAD
rustup show
cargo fmt --all -- --check
cargo clippy --locked --all-targets --all-features
```

Use a disposable store for tests (never migrate the production database with a development build). Windows PowerShell:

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

Stop if checks fail; do not install an unverified build. The historical hosted Windows CI hit an upstream unit_cmp Clippy error; macOS jobs were cancelled and a separate Windows build encountered missing libclang. A locally modified Windows candidate was subsequently built and installed with a matching SHA-256 and 1,470 TUI tests passed (2 ignored, plus 1 integration test); that is not proof that a fresh checkout builds on all platforms. No certified cross-platform release is claimed.

Close active Forge processes before replacing an executable. Back up any existing binary, user PATH and configuration. On Windows choose a stable directory, e.g. `$HOME\bin\forge` (or `D:\aiclis\forge` on the original PC). After a successful build:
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
On macOS/Linux copy the verified `target/release/forge` into a directory on PATH such as `~/.local/bin`, backing up any previous binary. Add that directory to your shell startup file if needed. Do not run upstream auto-update if you intend to retain the fork changes. Open a new terminal and verify the resolved executable. A system PATH entry can take precedence; resolve duplicates rather than deleting unrelated installations.

## 3. Connect OmniRoute

Install/start OmniRoute independently on the target PC. Substitute its actual OpenAI-compatible endpoint; the original PC uses `http://localhost:20128/v1`. Check `forge provider list` first; do not overwrite an existing namespace with different settings without reviewing it and backing up config.toml.

```sh
forge provider add --namespace omniroute --base-url http://localhost:20128/v1 --api-key-env OMNIROUTE_API_KEY --label OmniRoute
forge auth omniroute
forge auth omniroute --list
forge models
```

Enter the key locally, never commit it or paste it in logs. The key is stored by Forge in the OS keyring or encrypted fallback. The native auth command accepts stdin; on the original Windows PC an existing file holding only the key was piped to it, but this file is not a prerequisite and is not included in the repository. Avoid `--replace` unless intentionally rotating keys. Discovery without explicit `--model` seeds permits dynamic enumeration. `forge models` is discovery, not proof of inference support; do not run `--probe --all` unless willing to incur costs. The original PC listed 1,555 OmniRoute IDs and 1,567 total; counts change, some IDs are non-chat, and the custom provider is marked paid even when some aliases are free. Ollama unavailable and Codex CLI Win32 error 193 are separate optional-provider warnings. Choose a known chat-capable OmniRoute model.

## 4. Bring existing skills safely

Use a temporary, reviewed bundle with structure `bundle/skills/<slug>/SKILL.md` and its relative resources. Inventory user skills from e.g. ~/.claude/skills, ~/.codex/skills, ~/.agents/skills, ~/.config/opencode/skills and other explicitly chosen CLI locations. On Windows these are relative to the actual user home; OpenCode may use another configured directory. Keep project-only skills scoped to the project. Review frontmatter name/description, links, dependencies and scripts; reject symlinks/reparse points, traversal, credentials, unsafe files or missing resources. Resolve duplicate names explicitly; never silently overwrite an existing skill. Do not copy whole CLI profiles, hooks, secrets, permissions or MCP configs. Once reviewed:

```sh
forge skill import /path/to/bundle --scope user
forge commands
```

Use an absolute local path, quoted if it contains spaces. Native import skips existing assets; verify names and contents, and repeat import to check idempotence. The prior PC imported and discovered 140/140 accepted skills; 3 colliding entries and 13 rejected entries remained outside that bundle. This is not a portable prepackaged bundle or proof every imported skill runs in Forge. A reviewed Forge export can also be moved using `forge skill export <directory> --scope user` then `forge skill import <directory> --scope user`; inspect commands and agents too before importing.

## 5. Permission defaults (opt-in)

Normal mode is recommended for untrusted projects. For a single session use `forge chat --mode auto` (asks on risky actions), `--mode accept-edits`, or, only if you deliberately want YOLO, `forge chat --mode bypass`. Bypass removes normal Forge tool approval prompts; it does not grant OS privileges. Never use it in untrusted repositories or with unreviewed skills.

To opt in globally for new sessions, edit the user config.toml and set the root-level key (before TOML tables, without duplicating the key):
```toml
permission_mode = "bypass"
```
Preserve the rest, including OmniRoute. Windows config: `%APPDATA%\forge\forge\config\config.toml`. macOS: `~/Library/Application Support/dev.forge.forge/config.toml`; Linux: `${XDG_CONFIG_HOME:-$HOME/.config}/forge/config.toml`. Project settings/explicit arguments may override. Use `forge chat --mode default` to request normal mode. Restore the original permission_mode to undo.

## 6. Remember the last selected model in a NEW session

Forge persists /model pins per session, not as a global default. `forge chat --continue` resumes the conversation for the current directory; `--continue --all-dirs` resumes across directories. Neither starts a fresh conversation. The optional read-only helper [last_forge_model.py](../scripts/adaptive/last_forge_model.py) obtains the most recently active nonarchived top-level session with a nonempty pin. It respects the distinction between a pinned model and Mesh routing; it does NOT know the exact chronological order of /model changes across simultaneous sessions, and an explicit unpin does not erase an older pin. There is no native global last-selection feature in this source change.

### Windows PowerShell (persistent for this user)

Run from the cloned repository root, once per PowerShell edition. Copy the helper to a stable directory:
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
Append this function once, preserving other profile code (including Pax). Remove older conflicting forge functions/aliases from host-specific profiles; they load after the all-hosts profile. Python 3 must be on PATH. Optional: set the exact installed executable via `$exe = 'D:\aiclis\forge\forge.exe'` in place of Get-Command.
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
            else { Write-Warning 'Model lookup failed; using Mesh.' }
        } else { Write-Warning 'Python 3 is not available; using Mesh.' }
    } else { Write-Warning "Forge store/helper missing: $db" }
    if ($model) {
        Write-Host "[Forge] Restoring model: $model"
        & $exe chat --model $model
    } else { & $exe chat }
}
```
This launcher respects the global permission setting above; to enforce YOLO explicitly for bare launches, add `--mode bypass` to BOTH chat invocations only after opting in. Save and run:
```powershell
. $PROFILE.CurrentUserAllHosts
Get-Command forge -All
Test-Path (Join-Path ([Environment]::GetFolderPath('ApplicationData')) 'forge\forge\data\forge.db')
forge
```
The expected Windows data path is Roaming, not LocalAppData (see [directories ProjectDirs](https://docs.rs/directories/latest/directories/struct.ProjectDirs.html)). The config and helper survive shutdown and work from every directory for this user and PowerShell edition when profiles are loaded; repeat for Windows PowerShell 5.1 and PowerShell 7 if both are used. Not active in CMD, WSL, or -NoProfile shells. Do not weaken execution policies to load the profile.

### macOS/Linux (Bash or Zsh)

```sh
mkdir -p "$HOME/.local/share/forge-adaptive"
cp scripts/adaptive/last_forge_model.py "$HOME/.local/share/forge-adaptive/"
```
Append once to ~/.bashrc or ~/.zshrc (ensure login shell sources it):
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
Source the edited file. As on Windows the launcher inherits permission_mode; an explicit --mode bypass is optional and risky. This shell wrapper is not a native Forge feature.

## 7. Acceptance and rollback

Select a long chat-capable model via /model, send a harmless prompt if authorized, exit, start a fresh terminal in another directory, and check the restore message and actual model. Reboot and repeat. Verify long IDs and skill names at 24/40/80/120-column widths, arrow navigation, scroll, resize and Enter/Esc. Check `forge models` and `forge commands` still work; explicit CLI arguments are passed through. If no model is restored, check actual executable, profile loading, Python, FORGE_DB, file existence and helper output. If a saved model disappears from the live catalog, choose another or use `forge.exe chat`/ `command forge chat` to bypass wrapper. Never modify SQLite to fix a missing model. Remove the function/helper to undo, restore backups if needed. Do not overwrite a live store; back up history separately using the installed Forge backup command (see its help). The original PC's installation, key and catalog were verified, but these launchers have not yet been validated on that PC after reboot or across all OSes. Interactive picker acceptance and full model/skill compatibility remain pending.
