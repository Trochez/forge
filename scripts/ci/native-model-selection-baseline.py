"""Hosted baseline probe; never reads real user configuration or sends provider requests."""
from pathlib import Path

p = Path("crates/forge-cli/src/cli/commands/run/session.rs")
source = p.read_text(encoding="utf-8")
anchor = "    fn stdio_server(name: &str, command: &str, args: &[&str])"
assert source.count(anchor) == 1, "baseline source changed"
tests = r'''
    // Resolver-level reproduction: a session pin stands in for a manual choice.
    // This does not claim to drive a real TUI or a provider.
    #[test]
    fn forge_model_pref_baseline_probe_resume_control() {
        let store = Store::open_in_memory().unwrap();
        let a = store.create_session("/fixture/a", "default").unwrap();
        store.set_session_pinned_model(&a, Some("fixture::a")).unwrap();
        assert_eq!(
            pin_or_stored(&store, None, Some(&a)).as_deref(),
            Some("fixture::a")
        );
        assert_eq!(
            pin_or_stored(&store, Some("fixture::b".into()), Some(&a)).as_deref(),
            Some("fixture::b")
        );
    }

    #[test]
    fn forge_model_pref_baseline_probe_fresh() {
        let store = Store::open_in_memory().unwrap();
        let a = store.create_session("/fixture/a", "default").unwrap();
        store.set_session_pinned_model(&a, Some("fixture::a")).unwrap();
        assert_eq!(
            pin_or_stored(&store, None, None).as_deref(),
            Some("fixture::a"),
            "FORGE_MODEL_PREF_FRESH_MISMATCH"
        );
    }

    #[test]
    fn forge_model_pref_baseline_probe_assigned() {
        let store = Store::open_in_memory().unwrap();
        let a = store.create_session("/fixture/a", "default").unwrap();
        store.set_session_pinned_model(&a, Some("fixture::a")).unwrap();
        let b = store.create_session("/fixture/b", "default").unwrap();
        assert_ne!(a, b);
        assert_eq!(
            pin_or_stored(&store, None, Some(&b)).as_deref(),
            Some("fixture::a"),
            "FORGE_MODEL_PREF_ASSIGNED_MISMATCH"
        );
    }

'''
p.write_text(source.replace(anchor, tests + anchor), encoding="utf-8")
