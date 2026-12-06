# Native last-selected model — qualification build

This fork-local follow-up is independent of upstream PR [#1929](https://github.com/Adulari/forge/pull/1929), which only changes the adaptive model/skill pickers.

## Behavior

After installing a validated candidate, select the model once in the interactive `/model` picker (or `/model provider::model`). Fresh local `forge chat` and `forge run` sessions, including ACP-assigned UUIDs, read the durable user preference from the same normal Forge SQLite store. `/new` snapshots the current preference. Resumed sessions keep their historical pin, including Mesh; `--model` applies to that session without changing the global preference. Choosing Mesh explicitly is remembered. Automatic fallback, SDK-only switches and child-session pin changes are not global preferences.

The preference is an independent additive table with three states (Unset, Mesh, Pinned) and a monotonic revision. Existing installations start Unset until a new explicit selection is confirmed; we deliberately do not infer a preference from previous routing history. The explicit local switch commits the session pin and preference together after the pre-switch hook permits the change. No API key is stored in the table.

## Qualification and distribution

- Baseline expected-red: [47699894780](https://github.com/Trochez/forge/actions/runs/47699894780).
- Initial successful Windows candidate: [47709717993](https://github.com/Trochez/forge/actions/runs/47709717993), commit `5db31b8ea847257f4b47da161d7d173e4aa20e91`. The ZIP was independently verified: 53/53 offline process checks; executable SHA-256 `bfd2cd412b221a70336d689f6111b977f55a67914e30c51c2668574e55e0ac6f`.
- Later commits extend the manual hook, reset, routing and picker regression coverage. Check the exact HEAD's workflow and artifacts; the prior green run does not certify later commits.
- The Windows binary-unit test harness has unrelated Unix-only compilation errors; its resolver and hook tests run on Linux, and Windows runs the store/picker tests and real release-process acceptance using `--mock`. Neither proves real provider availability.

Hosted compilation is the intended distribution path; no local Rust build is required. Do not install a candidate until the exact source's tests, its SHA-256/provenance and reconciliation with the existing local build are verified. Actual OmniRoute and ACP acceptance remains a separate operator-controlled gate.

## Controlled installation and rollback

On a healthy disk, download the final qualified artifact, verify its `SHA256SUMS.txt` against `Get-FileHash -Algorithm SHA256`, and check the recorded source commit and version. Stop Forge sessions and jobs using the binary; leave unrelated jobs untouched. Keep an independently verified backup of the previous executable and consistent database backup (including SQLite WAL state when applicable); never copy a live database as if it were a consistent snapshot. Replace only the executable, not the configuration, keyring, skills, database or ACP settings. Select the desired model once in the new TUI. Check a fresh CLI run and two new ACP jobs with distinct UUIDs, compare their actual `modelUsage` with the requested model, then verify a resumed session keeps its prior pin. Use a permitted available provider; do not launch paid or production workloads to prove routing. After restarting the process, repeat the fresh-session check. A whole-PC reboot check is operator-controlled.

If validation fails, stop the new binary and restore the verified prior executable. The fork-local preference table is additive and does not bump the database schema version; the prior build should ignore it. Keep the backup and verify rollback before declaring success. Do not delete or overwrite session history. If the disk is unreliable or a safe backup is unavailable, defer installation.

## Current release gate

Candidate only. Pending: final source reconciliation, hosted requalification of the latest commit, real OmniRoute/ACP acceptance and operator-approved replacement. Do not label a candidate a stable upstream release.
