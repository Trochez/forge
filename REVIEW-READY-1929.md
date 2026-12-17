# PR #1929 — reviewer guide and reproducible qualification

Candidate: [1cfcee0f1d0ef51842c9c94cbda99bf14da1890c](https://github.com/Trochez/forge/commit/1cfcee0f1d0ef51842c9c94cbda99bf14da1890c)
Base: b80af3a64513eec1c9415c52cb2bd68b19bc5a4d. Review: https://github.com/Adulari/forge/pull/1929/files

This dossier is on a separate CI branch, not in the proposed upstream diff.

## Suggested review order

1. **Adaptive terminal pickers** — `forge-tui/src/app/render/list_view/adaptive.rs`, list_view, popups, picker and commands/palette. Inspect physical-line viewport, logical selection, Unicode/control escaping, and unchanged one-line ordinary commands.
2. **Remembered local model selection** — store/user_model_preference, schema, core/hooks_model, session_controls, session_history, CLI run/session, print_run and one_shot. Read [behavior contract](https://github.com/Trochez/forge/blob/1cfcee0f1d0ef51842c9c94cbda99bf14da1890c/docs/features/remembered-model.md). Review fresh vs resumed vs explicit CLI override, Mesh, rejected hooks, child and remote isolation, and additive database behavior. This is a separate behavioral concern; the maintainer may prefer a separate PR.
3. **Compatibility and test isolation** — store file identity/page cache, provider Unix-only helpers, config test-directory overrides, TUI home-path handling and regression fixtures. No blanket lint allowance. The unchanged upstream baseline fails Windows Clippy (run 49849447261).

## Verified independent evidence (exact candidate)

- [Linux and Windows qualification plus Windows release acceptance](https://github.com/Trochez/forge/actions/runs/49901912817): three jobs passed; macOS ARM job cancelled before steps; overall run is red, not a code failure observed on macOS.
- [Native macOS 15.8.3 Intel qualification](https://github.com/Trochez/forge/actions/runs/49911012757): passed; TUI unit tests 1518 passed, 0 failed, 2 ignored, plus one integration test passed. Strict TUI Clippy passed.
- Full workspace, Linux release and native Apple Silicon qualification are pending until CI reports results. Official upstream CI/security/mobile checks require maintainer authorization; independent evidence is not a substitute.

## Reproduce locally (disposable environment; no real store)

```bash
git checkout 1cfcee0f1d0ef51842c9c94cbda99bf14da1890c
export FORGE_DB="$(mktemp -d)/forge.db"
cargo fmt --all -- --check
python scripts/ci/architecture_size.py
cargo test --locked -p forge-agent-tui
cargo clippy --locked -p forge-agent-tui --all-targets -- -D warnings
cargo test --locked -p forge-agent-store model_preference
cargo test --locked -p forge-agent-store --lib page_cache::
cargo test --locked -p forge-agent --bin forge model_preference_fresh_assigned_resume_override_and_mesh
cargo test --locked -p forge-agent-core --lib model_preference_
bash scripts/ci/rust-checks.sh
cargo test --locked --all --all-features
```

## Visual and performance acceptance (not yet measured)

Use a disposable configuration/database and synthetic model IDs, not a production account. Compare the base and candidate at 24, 40, 80 and 120 columns; capture long ID wrapping, search highlighting, physical scrolling, selected item, skill names, and ordinary commands. Include a real terminal recording or actual buffer dumps, not mockups. Record p50/p95 for filtering and navigation using the same 5,000 model fixture and machine/toolchain. Existing functional test `large_catalog_filters_full_ids_and_keeps_the_selected_model` does not by itself establish latency. Existing `skill_render_in_terminal_buffer_preserves_long_name` verifies rendered content at 24 and 80 columns.

## Surface scope

The adaptive layout is terminal-specific. Desktop/web/mobile do not consume the Ratatui renderer. The remembered model preference changes shared storage and CLI startup behavior, and requires explicit review of remote and other surfaces; no live verification of those surfaces is claimed here. See upstream AGENTS.md on cross-surface behavior. Do not declare complete merge readiness until these concerns and official checks are resolved.

## Remaining maintainer action

Authorize official workflows for the fork PR. The old PR description is stale; use the suggested replacement in this guide's companion PR message. Do not merge until branch protection is satisfied.

## Qualification correction — 2026-12-16

Run [49916807795](https://github.com/Trochez/forge/actions/runs/49916807795) passed workspace/vendor formatting, strict workspace/vendor Clippy, vendor tests and native Linux release build. The CLI test binary reported 2291 passed, 16 failed, 2 ignored. The global FORGE_TEST_CONFIG_DIR and FORGE_TEST_DATA_DIR overrides take precedence over XDG directories used by account-sync and outage fixtures, so the full suite must run without them (still with an isolated FORGE_DB). A process-detection test also failed; attribution remains pending. The native Ubuntu release uses glibc 2.39 and is not a portable artifact; use the repository's pinned Bullseye build script and unchanged runtime-dependency check. Apple Silicon run [49916804986](https://github.com/Trochez/forge/actions/runs/49916804986) was cancelled with no steps/logs. Do not infer a code failure or an ARM64 pass. Keep previously passing checks as evidence for this unchanged candidate. The corrected workflow reruns only full tests and portable Linux release. No candidate code changed.

## Fixture qualification update

[Run 49942760386](https://github.com/Trochez/forge/actions/runs/49942760386) reproduced all four original failures on upstream (process detection and three LSP tests), passed corrected baseline, five stability cycles (130 tests), formatting and strict affected-crate Clippy, and passed all four original failing tests in the experimental full workspace. Full workspace: 9219 passed, 1 failed, 48 ignored. Remaining failure is the unmodified upstream shell fixture output_survives_a_detached_process_holding_the_pipe: group cleanup can win the race with setsid. Local isolated Linux pipe/group experiment verified the readiness handshake. Test-only patches are in 5f3ebb3d511392464311cdeb5ccf3af4a1637d97 (upstream) and 4f1273cac423d8c2e64a2c57eb966d1db68ed3b3 (experimental candidate); not part of PR #1929 yet. New gate checks the detached fixture ten times on both variants before the candidate full suite; no assertion removed and no production changes. Do not equate experimental results with original PR HEAD.
