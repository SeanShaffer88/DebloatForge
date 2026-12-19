import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import debloatforge as df
import pytest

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
    assert plan and all(bool(p["operation"]) == p["exact_undo_supported"] for p in plan)
    assert not any("command" in item for item in plan)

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

FIRST = "show-file-extensions"
SECOND = "disable-tips"
SELECTION = [{"id": FIRST}, {"id": SECOND}]


class MemoryRegistry:
    owner = ["TEST", "S-1-SYNTHETIC"]

    def __init__(self, initial=None):
        self.values = {FIRST: 37, SECOND: None} if initial is None else initial
        self.writes = []
        self.before_write = lambda *_: None

    @staticmethod
    def name(target):
        return next(key for key, value in df.recovery.OPERATIONS.items() if value == target)

    def read(self, target, writable=False):
        return self.values[self.name(target)]

    def write(self, target, value):
        name = self.name(target)
        self.before_write(name, value)
        self.writes.append((name, value))
        self.values[name] = value


def test_failed_checkpoint_changes_nothing(tmp_path):
    registry = MemoryRegistry()
    def fail(cmd):
        assert "Get-ComputerRestorePoint" in cmd and "-WarningAction Stop" in cmd
        return type("Failure", (), {"returncode": 1})()
    with pytest.raises(ValueError, match="restore point"):
        df.apply_tweaks(SELECTION, runner=fail, undo_dir=tmp_path, restore_point=True, registry=registry)
    assert not registry.writes and not list(tmp_path.iterdir())


def test_unsupported_selection_changes_nothing(tmp_path):
    registry = MemoryRegistry()
    with pytest.raises(ValueError, match="Nothing|nothing"):
        df.apply_tweaks([{"id": FIRST}, {"id": "unknown"}], undo_dir=tmp_path, registry=registry,
                        restore_point=True, runner=lambda _: pytest.fail("checkpoint called"))
    assert not registry.writes and not list(tmp_path.iterdir())


def test_actual_value_and_absence_restored_in_reverse(tmp_path):
    registry = MemoryRegistry()
    progress = []
    def check_journal(tid, value):
        entries = json.loads(next(tmp_path.glob("undo-*.json")).read_text())["entries"]
        assert next(e["state"] for e in entries if e["id"] == tid) == "pending"
    registry.before_write = check_journal
    path, applied = df.apply_tweaks(SELECTION, runner=fake_runner, restore_point=True,
                                    undo_dir=tmp_path, registry=registry,
                                    on_progress=lambda *args: progress.append(args))
    assert all(item["changed"] for item in applied)
    assert progress == [(1, 2, FIRST), (2, 2, SECOND)]
    assert df.latest_undo_log(tmp_path) == path
    assert [r["id"] for r in df.undo_from_log(path, registry=registry)] == [SECOND, FIRST]
    assert registry.writes == [(FIRST, 0), (SECOND, 0), (SECOND, None), (FIRST, 37)]
    assert df.undo_from_log(path, registry=registry) == []
    assert df.latest_undo_log(tmp_path) is None


def test_noop_is_not_journaled_as_a_mutation(tmp_path):
    registry = MemoryRegistry({FIRST: 0})
    path, results = df.apply_tweaks(SELECTION[:1], undo_dir=tmp_path, registry=registry)
    assert not results[0]["changed"]
    assert json.loads(path.read_text())["entries"] == []
    assert not registry.writes


def test_failed_second_write_keeps_evidence_and_blocks_ambiguous_undo(tmp_path):
    registry = MemoryRegistry()
    def fail(tid, _):
        if tid == SECOND:
            raise OSError("synthetic failure")
    registry.before_write = fail
    path, results = df.apply_tweaks(SELECTION, undo_dir=tmp_path, registry=registry)
    assert [r["returncode"] for r in results] == [0, 1]
    assert [e["state"] for e in json.loads(path.read_text())["entries"]] == ["applied", "pending"]
    with pytest.raises(ValueError, match="interrupted"):
        df.undo_from_log(path, registry=registry)
    assert registry.writes == [(FIRST, 0)]


def test_undo_refuses_other_owner_and_changed_value(tmp_path):
    registry = MemoryRegistry()
    path, _ = df.apply_tweaks(SELECTION, undo_dir=tmp_path, registry=registry)
    registry.owner = ["TEST", "OTHER"]
    with pytest.raises(ValueError, match="different"):
        df.undo_from_log(path, registry=registry)
    registry.owner = MemoryRegistry.owner
    registry.values[FIRST] = 9
    with pytest.raises(ValueError, match="changed"):
        df.undo_from_log(path, registry=registry)
    assert registry.writes == [(FIRST, 0), (SECOND, 0)]


@pytest.mark.parametrize("content", [
    '{"entries":[{"id":"legacy","undo_powershell":"never execute"}]}',
    '{"version":2,"version":2,"owner":[],"entries":[]}',
    '{"version":2,"owner":[],"entries":[{"id":"unknown","before":3,"desired":0,"state":"applied"}]}',
])
def test_undo_refuses_untrusted_journal(tmp_path, content):
    file = tmp_path / "undo-synthetic.json"
    file.write_text(content)
    registry = MemoryRegistry()
    with pytest.raises(ValueError):
        df.undo_from_log(file, registry=registry)
    assert not registry.writes


def test_cli_apply_checkpoint_failure_prints_no_success(tmp_path, monkeypatch, capsys):
    registry = MemoryRegistry()
    monkeypatch.setattr(df.platform, "system", lambda: "Windows")
    original_apply = df.apply_tweaks
    def synthetic_apply(tweaks, restore_point):
        return original_apply(tweaks, restore_point=restore_point, undo_dir=tmp_path,
                              registry=registry,
                              runner=lambda _: type("Failure", (), {"returncode": 1})())
    monkeypatch.setattr(df, "apply_tweaks", synthetic_apply)
    status = df.main(["apply", "--tweaks", FIRST, "--yes"])
    captured = capsys.readouterr()
    assert status == 1 and not captured.out
    assert "Nothing applied" in captured.err and not registry.writes


def test_missing_key_fails_before_creating_journal(tmp_path):
    registry = MemoryRegistry()
    def missing(*args, **kwargs):
        raise FileNotFoundError("synthetic missing key")
    registry.read = missing
    with pytest.raises(ValueError, match="could not capture|Could not capture"):
        df.apply_tweaks(SELECTION[:1], undo_dir=tmp_path, registry=registry)
    assert not registry.writes and not list(tmp_path.iterdir())


def test_default_profile_matches_only_exact_undo_allowlist(capsys):
    assert df.main(["plan"]) == 0
    parsed = json.loads(capsys.readouterr().out)
    assert parsed["profile"] == "reversible"
    assert {entry["id"] for entry in parsed["plan"]} == set(df.recovery.OPERATIONS)
    assert all(entry["exact_undo_supported"] for entry in parsed["plan"])
