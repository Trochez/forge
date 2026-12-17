## What and why

Make long provider-qualified model identifiers and skill names readable in Forge's terminal selectors, and remember an explicitly accepted local model selection across fresh sessions. Motivated by a catalog of 1,555 OmniRoute model IDs and 140 skills.

## Scope

- Adaptive model/skill rendering: responsive widths, multi-line rows, physical scrolling, logical selection, search highlighting, Unicode/control handling, compact ordinary commands.
- Remembered model preference: transactional local store, fresh/resumed/explicit override/Mesh semantics, child/remote isolation. See [behavior contract](https://github.com/Trochez/forge/blob/4f1273cac423d8c2e64a2c57eb966d1db68ed3b3/docs/features/remembered-model.md).
- Cross-platform compatibility and test isolation fixes; test-only synchronization fixes for pre-existing process/LSP/shell fixtures. No assertions removed.

## Validation

Exact HEAD `4f1273cac423d8c2e64a2c57eb966d1db68ed3b3`: [full qualification](https://github.com/Trochez/forge/actions/runs/49950060227) — **9,220 passed, 0 failed, 48 ignored; 150 additional stability checks passed; Rustfmt and strict affected-crate Clippy passed**. Earlier [upstream reproduction](https://github.com/Trochez/forge/actions/runs/49942760386) demonstrated the four original process/LSP failures on upstream itself.

Production-identical ancestor `1cfcee0` passed [Linux/Windows qualification](https://github.com/Trochez/forge/actions/runs/49901912817), [macOS Intel](https://github.com/Trochez/forge/actions/runs/49911012757), workspace/vendor Clippy and vendor tests, and [portable Linux release](https://github.com/Trochez/forge/actions/runs/49921256971). Later commits are test-only. ARM64 qualification was cancelled before starting; no ARM64 pass claimed.

[Shared application qualification](https://github.com/Trochez/forge/actions/runs/49967818536) passed on exact HEAD: 326 Vitest files, 2,056 tests, zero failures; strict lint, typecheck, parity guards, Tauri version compatibility, web export and bundle budget passed. This is not a native Tauri build or live UI certification.

Full reviewer dossier: https://github.com/Trochez/forge/blob/evidence/pr1929-final-review/REVIEW-READY-1929.md

## Review notes

Official upstream CI/security/mobile approval remains required. [Visual captures and measured performance](https://github.com/Trochez/forge/actions/runs/49965667947) completed successfully: 5,000 models, 100 samples, all measured p95 < 100 µs. Full IDs and skill names are visible in actual terminal buffers; command center at 24 columns remains blank in both versions. The layout changes are Ratatui-specific. The existing shared native/web/Tauri UI remembers per-server/project defaults, whereas the new CLI preference is local database-wide. Remote SDK switching intentionally remains session-only. No mobile/protocol files changed. Please confirm this local-only scope or request a linked cross-surface follow-up under AGENTS.md; live UI verification remains pending.

Thank you for reviewing. The test-only fixture corrections can be considered separately if preferred.
