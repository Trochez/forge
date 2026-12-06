"""Run the release executable in fresh processes using the offline mock provider.
Only an ephemeral CI database is seeded. This checks startup/persistence, not a live
provider or the TUI's manual switch handler. That handler is covered separately.
"""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import uuid

exe = Path(sys.argv[1]).resolve(strict=True)
report = Path(sys.argv[2]).resolve()
report.parent.mkdir(parents=True, exist_ok=True)
results = []
A = "groq::llama-3.1-8b-instant"
B = "openai::gpt-4o-mini"
C = "openai::gpt-4o"

def check(label, condition, detail=None):
    results.append({"check": label, "passed": bool(condition), "detail": detail})
    if not condition:
        raise AssertionError(f"{label}: {detail}")

try:
    with tempfile.TemporaryDirectory(prefix="forge-native-pref-") as td:
        root = Path(td)
        db = root / "forge-fixture.db"
        env = os.environ.copy()
        for key in list(env):
            if key.startswith("FORGE_") or key.endswith(("_API_KEY", "_ACCESS_TOKEN", "_AUTH_TOKEN")):
                del env[key]
        env.update(FORGE_DB=str(db), FORGE_TEST_CONFIG_DIR=str(root / "config"),
                   FORGE_TEST_DATA_DIR=str(root / "data"))
        for name in ("a", "b", "config", "data"):
            (root / name).mkdir()

        def cli(label, cwd, args, expect_success=True):
            completed = subprocess.run(
                [str(exe), "run", "--mock", "--no-publish-to-fleet",
                 "--output-format", "json", *args, "Reply with OK."],
                cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                capture_output=True, text=True, encoding="utf-8",
                errors="replace", timeout=120,
            )
            # Fixture-only output, no real prompts, credentials or history.
            (report.parent / (label + ".log")).write_text(
                completed.stdout + "\nSTDERR\n" + completed.stderr,
                encoding="utf-8",
            )
            check(label + "_exit", (completed.returncode == 0) == expect_success,
                  completed.returncode)
            if expect_success:
                json.loads(completed.stdout.strip())

        def rows():
            with sqlite3.connect(db) as conn:
                return dict(conn.execute("SELECT id, pinned_model FROM session"))

        def preference(model):
            with sqlite3.connect(db) as conn:
                conn.execute(
                    "INSERT INTO user_model_preference(singleton, model, revision) "
                    "VALUES (1, ?, 1) ON CONFLICT(singleton) DO UPDATE SET "
                    "model=excluded.model, revision=user_model_preference.revision+1", (model,)
                )

        def pref():
            with sqlite3.connect(db) as conn:
                return conn.execute("SELECT model, revision FROM user_model_preference WHERE singleton=1").fetchone()

        def fresh(label, cwd, expected, *extra):
            before = rows()
            cli(label, cwd, list(extra))
            after = rows()
            added = set(after) - set(before)
            check(label + "_new_session", len(added) == 1, sorted(added))
            sid = added.pop()
            check(label + "_pin", after[sid] == expected, after[sid])
            return sid

        initial = str(uuid.uuid4())
        cli("unset", root / "a", ["--session-id", initial])
        check("unset_uses_mesh", rows().get(initial) is None)
        check("unset_not_persisted_by_routing", pref() is None)
        preference(A)
        a = fresh("fresh_a", root / "a", A)
        b = str(uuid.uuid4())
        cli("assigned_a", root / "b", ["--session-id", b])
        check("assigned_a_pin", rows().get(b) == A, rows().get(b))
        preference(B)
        fresh("fresh_b_cross_workspace", root / "b", B)
        cli("resume_a", root / "a", ["--resume", a])
        check("resume_preserves_a", rows().get(a) == A, rows().get(a))
        check("resume_preserves_global_b", pref() == (B, 2), pref())
        fresh("explicit_c", root / "a", C, "--model", C)
        check("override_is_session_only", pref() == (B, 2), pref())
        fresh("after_override_b", root / "b", B)
        preference(None)
        fresh("mesh", root / "a", None)
        check("mesh_choice_preserved", pref() == (None, 3), pref())
        cli("duplicate_uuid", root / "b", ["--session-id", b], False)
        check("duplicate_did_not_mutate_pin", rows().get(b) == A, rows().get(b))
        cli("invalid_uuid", root / "b", ["--session-id", "not-a-uuid"], False)
        check("invalid_did_not_mutate_preference", pref() == (None, 3), pref())
finally:
    report.write_text(json.dumps({"checks": results, "passed": sum(r["passed"] for r in results),
                                 "failed": sum(not r["passed"] for r in results)}, indent=2),
                      encoding="utf-8")
