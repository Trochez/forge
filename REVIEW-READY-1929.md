# PR #1929 — review dossier

**Current PR HEAD:** [4f1273cac423d8c2e64a2c57eb966d1db68ed3b3](https://github.com/Trochez/forge/commit/4f1273cac423d8c2e64a2c57eb966d1db68ed3b3); upstream base b80af3a64513eec1c9415c52cb2bd68b19bc5a4d. This dossier and measurement instrumentation are outside the PR.

## Scope and review order

1. Adaptive terminal model and skill pickers: full provider-qualified IDs, responsive multi-line layouts, physical scrolling, logical selection, search highlighting, compact ordinary commands.
2. Remembered local model selection: [behavior contract](https://github.com/Trochez/forge/blob/4f1273cac423d8c2e64a2c57eb966d1db68ed3b3/docs/features/remembered-model.md). Fresh sessions use the remembered choice; resumed sessions retain historical pins; explicit CLI overrides do not update preference; Mesh is a choice; remote and child switches do not overwrite local preference. Additive SQLite state and transactional writes.
3. Platform compatibility and test isolation: file identity, page cache, Unix-only helpers and path handling. Five test failures were resolved with bounded readiness checks and a foreground LSP fixture that preserves stdin/stdout; no runtime implementation altered by the last four commits.

## Exact HEAD acceptance

- [Run 49950060227](https://github.com/Trochez/forge/actions/runs/49950060227): SUCCESS, both jobs; 9,220 passed, 0 failed, 48 ignored across 79 test results. Rustfmt and strict Clippy on CLI, LSP, tools passed. 140 repeated fixture tests on the candidate and 10 on corrected upstream passed. No exclusions introduced.
- [Run 49942760386](https://github.com/Trochez/forge/actions/runs/49942760386): all four earlier failures reproduced on original upstream and passed after test-only fixes. The fifth shell race was observed in an unchanged upstream fixture and the final fix passed ten repetitions on each branch.
- Prior production-identical ancestor 1cfcee0: [Linux/Windows](https://github.com/Trochez/forge/actions/runs/49901912817), [macOS Intel](https://github.com/Trochez/forge/actions/runs/49911012757), [full workspace/vendor Clippy and vendor tests](https://github.com/Trochez/forge/actions/runs/49916807795), [portable Linux release](https://github.com/Trochez/forge/actions/runs/49921256971), GLIBC 2.30 and GLIBCXX 3.4.22. Ancestor runs are not claimed as exact-head platform checks; the four subsequent commits change test code only.

## Reproduce
Use an isolated database and do not set global FORGE_TEST_CONFIG_DIR/FORGE_TEST_DATA_DIR for the full workspace suite, because upstream fixtures manage their own XDG directories.

```bash
git checkout 4f1273cac423d8c2e64a2c57eb966d1db68ed3b3
export FORGE_DB="$(mktemp -d)/forge.db"
cargo fmt --all -- --check
bash scripts/ci/rust-checks.sh
cargo test --locked --all --all-features --no-fail-fast
bash scripts/ci/build-portable-linux.sh x86_64-unknown-linux-gnu
scripts/check-linux-runtime-deps.sh target/x86_64-unknown-linux-gnu/release/forge
```

## Measured rendering evidence — 16 December 2026 (Colombia time)

[Successful run 49965667947](https://github.com/Trochez/forge/actions/runs/49965667947), [artifact 17076947277](https://github.com/Trochez/forge/actions/runs/49965667947/artifacts/17076947277). Same runner, release tests, 5,000 synthetic catalog rows, 100 samples following ten warmups. Test instrumentation only, not part of PR.

| Operation | Base p50/p95 µs | Candidate p50/p95 µs |
|---|---:|---:|
| Filter | 64 / 78 | 59 / 72 |
| Navigate | 1 / 1 | 1 / 1 |
| Filtered render, 24 columns | 45 / 67 | 51 / 63 |
| Filtered render, 40 columns | 50 / 67 | 57 / 64 |
| Filtered render, 80 columns | 61 / 70 | 68 / 75 |
| Filtered render, 120 columns | 68 / 76 | 80 / 87 |

All measured p95 values below 100 µs; modest render overhead trades for readability. No statistical generalization, memory benchmark, unfiltered render benchmark, or end-to-end UI latency claimed. Actual Ratatui buffers demonstrate full provider-qualified model IDs and skill palette names at 24/40/80/120 columns, command center at 40/80/120. Command center is blank at 24 columns on both base and candidate, a pre-existing limitation. Buffer capture does not establish live terminal interaction or color/highlight fidelity.

```text
Base, 24 columns:
│  ❯ provider…  avai…  │

Candidate, 24 columns:
│  ❯ fixture::provide  │
│    r/very-long-mode  │
│    l-identifier-wit  │
│    h-distinct-suffi  │
│    x-4321            │
```

## Shared interface scope audit

- No mobile, Tauri, protocol, or dependency manifest files changed in the 30-file PR. Upstream changed-groups.sh classifies Rust changes as Rust/format/release, not mobile_app/mobile_tauri. Official aggregate checks still require authorization.
- Expo native, react-native-web, and Tauri share the same TypeScript UI (docs/architecture/mobile-desktop-parity.md). Tauri is a standalone shell wrapping the web export (mobile/src-tauri/Cargo.toml).
- The adaptive Ratatui layout changes are terminal-specific; they do not implement new remote picker layouts. The existing models screen uses searchable rows and accessibility labels, not the TUI renderer.
- The existing remote new-session form remembers project/server-specific defaults in secure storage (mobile/src/lib/newSessionDefaults.ts), preserves explicitly touched fields and sends an explicit model when selected (mobile/src/app/new-session.tsx). This is distinct from the new local database-wide remembered preference.
- hooks_model.rs writes the remembered preference on command/picker sources and uses session-only pinning on sdk sources; existing core tests cover SDK isolation, Mesh and veto. CLI startup gives explicit model/resume precedence. These are code/test observations, not certification of every live remote path or proof of feature parity.
- Under AGENTS.md, the maintainer must accept the local-only persistence boundary in writing or require a linked follow-up before release; live verification remains pending. The test-only fixes do not alter production remote UI. Do not claim all surfaces share the new global default.
- Independent shared-app lint, typecheck, Vitest, parity guards and web export passed on exact HEAD. They are additional evidence, not a substitute for live UI validation or official checks.
- Apple Silicon remains unverified: macos-15 and macos-26 were cancelled without job steps. No more blind retries; use a confirmed available native ARM64 runner or maintainer-approved exception. Intel macOS is already qualified on the production-identical ancestor.

## Shared application acceptance — 16 December 2026 (Colombia time)

[Run 49967818536](https://github.com/Trochez/forge/actions/runs/49967818536) SUCCESS on exact PR HEAD 4f1273cac423d8c2e64a2c57eb966d1db68ed3b3; [artifact 17076343220](https://github.com/Trochez/forge/actions/runs/49967818536/artifacts/17076343220). All steps passed: upstream change classification (rust_fmt, rust, release_build), parity inventory (146 files, 73 behavioral boundaries), parity guard tests, compatible Tauri crate 2.12.5/API 2.12.4, locked npm install, strict lint, typecheck, 326 Vitest files / 2,056 tests / zero failures, web export, bundle budget and unchanged source. Bundle entry 4,932,296 bytes and total JS 5,365,384 bytes, both +2.8% versus the repository's stored budget baseline, within budget. That comparison is not a measurement of the PR's effect. Non-blocking React BoundedList key warnings and Node/action deprecation warnings were emitted. No native Tauri build, live UI test, or security approval is implied by this run.

## Handoff decision

**Independent qualification complete within the measured scope. GO-REVIEW-READY remains conditional**, not a merge approval. Three consecutive independent runs passed: 49950060227 (workspace), 49965667947 (render/performance), 49967818536 (shared app). 9,220 Rust and 2,056 TypeScript tests passed, with 48 existing ignored Rust tests and 150 additional repeated fixture checks. The latter are repetitions, not unique tests. No new execution is necessary on the unchanged HEAD merely to repeat these results.

Official checks on 4f1273cac423d8c2e64a2c57eb966d1db68ed3b3: [CI](https://github.com/Adulari/forge/actions/runs/49965303028), [security](https://github.com/Adulari/forge/actions/runs/49965302999), [mobile-typecheck](https://github.com/Adulari/forge/actions/runs/49965303072) all action_required. Maintainer florisvoskamp is already requested; no submitted reviews, review threads or comments observed at handoff. Do not re-request or spam. Author should update the stale title/body using PR-BODY-1929.md. Maintainer should authorize the official checks and decide whether the local-only persistence scope is acceptable or requires linked cross-surface follow-up before release. Native ARM64 and live UI verification are not certified. No merge until required gates and review decisions are satisfied.

## Remaining review items

- Official CI, security and mobile checks require maintainer authorization; do not merge before branch protection passes.
- Native Apple Silicon has repeatedly been cancelled before job steps; no ARM64 certification claimed.
- Completed actual before/after terminal buffer captures and 5,000-model timing instrumentation: base 8c40e0906fff30ae317b0a1f73d1ed62b9a5ca44, candidate 695aefbd22f18fd85bebb65a35c9e919f8d3e748. These measurement commits are not the PR HEAD and add only test instrumentation. Results above.
- Shared interface source audit completed above; independent app checks passed; live verification/maintainer scope decision pending.
- The PR title/body require updating by an authorized author; previous API attempts returned 403. See PR-BODY-1929.md.
