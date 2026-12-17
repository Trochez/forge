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

## Remaining review items

- Official CI, security and mobile checks require maintainer authorization; do not merge before branch protection passes.
- Native Apple Silicon has repeatedly been cancelled before job steps; no ARM64 certification claimed.
- Actual before/after terminal buffer captures and 5,000-model timing instrumentation dispatched separately: base 8c40e0906fff30ae317b0a1f73d1ed62b9a5ca44, candidate 695aefbd22f18fd85bebb65a35c9e919f8d3e748. These measurement commits are not the PR HEAD and add only test instrumentation. No performance result claimed before run completion.
- Adaptive layout is TUI-specific; shared persistence behavior requires review of remote/desktop/web/mobile semantics and live verification where relevant.
- The PR title/body require updating by an authorized author; previous API attempts returned 403. See PR-BODY-1929.md.
