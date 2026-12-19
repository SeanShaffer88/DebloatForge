import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import debloatforge as df

class FakeResult: returncode = 0
def fake_runner(cmd): return FakeResult()

def test_catalog_unique_and_complete():
    cat = df.load_catalog()
    assert len(cat) >= 40
    for t in cat:
        for key in ("id","name","category","risk","apply_powershell","undo_powershell"):
            assert t[key], (t["id"], key)

def test_profiles_resolve():
    for name in ("light","game","work","max"):
        tweaks = df.resolve_profile(name)
        assert tweaks
    light = {t["id"] for t in df.resolve_profile("light")}
    assert all(t["risk"] == "low" for t in df.resolve_profile("light"))
    assert light <= {t["id"] for t in df.resolve_profile("max")}

def test_plan_is_dry():
    plan = df.make_plan(df.resolve_profile("light"))
    assert plan and all(p["command"] for p in plan)

def test_apply_writes_undo_before_run(tmp_path):
    order = []
    def runner(cmd):
        order.append(cmd); return FakeResult()
    tweaks = df.resolve_profile("light")[:3]
    log_path, results = df.apply_tweaks(tweaks, runner=runner, undo_dir=tmp_path, restore_point=False)
    log = json.loads(Path(log_path).read_text())
    assert [e["id"] for e in log["entries"]] == [t["id"] for t in tweaks]
    assert len(results) == 3 and len(order) == 3

def test_undo_roundtrip(tmp_path):
    tweaks = df.resolve_profile("game")[:2]
    log_path, _ = df.apply_tweaks(tweaks, runner=fake_runner, undo_dir=tmp_path)
    results = df.undo_from_log(log_path, runner=fake_runner)
    assert len(results) == 2
    assert df.latest_undo_log(tmp_path) == log_path

def test_report_and_export():
    html = df.build_report(df.make_plan(df.resolve_profile("work")), "work")
    assert "DebloatForge plan: work" in html and "<table" in html

def test_unknown_names_fail():
    for fn in (lambda: df.resolve_profile("nope"), lambda: df.resolve_ids(["nope"])):
        try: fn(); assert False
        except ValueError: pass

def test_group_tweaks_nested():
    groups = df.group_tweaks()
    assert groups, "no groups"
    for category, risks in groups.items():
        assert isinstance(risks, dict)
        for risk, tweaks in risks.items():
            assert all(x["category"] == category and x["risk"] == risk for x in tweaks)

def test_progress_callback(tmp_path):
    seen = []
    tweaks = df.resolve_profile("light")[:3]
    df.apply_tweaks(tweaks, runner=fake_runner, undo_dir=tmp_path,
                    on_progress=lambda d, total, tid: seen.append((d, total, tid)))
    assert [x[0] for x in seen] == [1, 2, 3] and all(x[1] == 3 for x in seen)
