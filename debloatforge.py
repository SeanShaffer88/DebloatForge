#!/usr/bin/env python3
"""DebloatForge - local-first Windows debloat suite.

Safe by default: `plan` is a dry run. `apply` needs --yes, runs only on
Windows, writes an undo log first, and can create a restore point.
Stdlib only. No network use at any point.
"""
import argparse, json, os, platform, secrets, subprocess, sys
import recovery
from pathlib import Path

HERE = Path(__file__).resolve().parent
CATALOG_PATH = HERE / "catalog.json"
PROFILES_PATH = HERE / "profiles.json"
UNDO_DIR = Path.home() / ".debloatforge" / "undo"
DEFAULT_PROFILE = "reversible"

def load_catalog(path=CATALOG_PATH):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    ids = [t["id"] for t in data["tweaks"]]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate tweak id in catalog")
    return data["tweaks"]

def load_profiles(path=PROFILES_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def resolve_profile(name, profiles=None, catalog=None):
    profiles = profiles if profiles is not None else load_profiles()
    catalog = catalog if catalog is not None else load_catalog()
    if name not in profiles:
        raise ValueError(f"unknown profile: {name}")
    by_id = {t["id"]: t for t in catalog}
    out = []
    for tid in profiles[name]["tweaks"]:
        if tid not in by_id:
            raise ValueError(f"profile {name} names unknown tweak {tid}")
        out.append(by_id[tid])
    return out

def resolve_ids(ids, catalog=None):
    catalog = catalog if catalog is not None else load_catalog()
    by_id = {t["id"]: t for t in catalog}
    out = []
    for tid in ids:
        if tid not in by_id:
            raise ValueError(f"unknown tweak: {tid}")
        out.append(by_id[tid])
    return out

def make_plan(tweaks):
    result = []
    for t in tweaks:
        target = recovery.OPERATIONS.get(t["id"])
        result.append({"id": t["id"], "name": t["name"], "category": t["category"],
                       "risk": t["risk"], "requires_admin": t["requires_admin"],
                       "requires_reboot": t["requires_reboot"], "exact_undo_supported": target is not None,
                       "operation": {"key": "HKCU\\" + target[0], "value": target[1], "dword": target[2]}
                       if target else None})
    return result

def default_runner(command):
    powershell = Path(os.environ["SystemRoot"]) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    return subprocess.run([str(powershell), "-NoProfile", "-NonInteractive",
                           "-Command", command], capture_output=True, text=True, timeout=180)

def create_restore_point(runner=default_runner):
    label = "DebloatForge-" + secrets.token_hex(16)
    return runner("$ErrorActionPreference = 'Stop'; "
                  f"Checkpoint-Computer -Description '{label}' -RestorePointType 'MODIFY_SETTINGS' -WarningAction Stop; "
                  f"if (-not (Get-ComputerRestorePoint | Where-Object Description -EQ '{label}')) "
                  "{ throw 'Restore point could not be verified.' }")

def group_tweaks(catalog=None):
    """Nested grouping: category -> risk -> [tweaks], sorted at each level."""
    catalog = catalog if catalog is not None else load_catalog()
    groups = {}
    for t in catalog:
        groups.setdefault(t["category"], {}).setdefault(t["risk"], []).append(t)
    return {c: {r: sorted(ts, key=lambda x: x["name"]) for r, ts in sorted(risks.items())}
            for c, risks in sorted(groups.items())}

def apply_tweaks(tweaks, runner=default_runner, undo_dir=UNDO_DIR, restore_point=False,
                 on_progress=None, *, registry=None):
    """Preflight exact rollback for the whole selection before creating a checkpoint."""
    prepared = recovery.prepare(tweaks, registry)
    if restore_point and create_restore_point(runner).returncode != 0:
        raise ValueError("Could not create and verify the requested restore point. Nothing applied.")
    return recovery.apply(prepared, undo_dir, on_progress)

def undo_from_log(log_path, on_progress=None, *, registry=None):
    return recovery.undo(log_path, registry, on_progress)

def latest_undo_log(undo_dir=UNDO_DIR):
    for path in sorted(Path(undo_dir).glob("undo-*.json"), reverse=True):
        try:
            log = recovery.load(path)
        except (OSError, ValueError):
            return path  # Surface unreadable and legacy files explicitly rather than skipping them.
        if any(entry["state"] != "restored" for entry in log["entries"]):
            return path
    return None

def build_report(plan, profile_name):
    rows = "\n".join(
        f"<tr><td>{p['id']}</td><td>{p['name']}</td><td>{p['category']}</td>"
        f"<td>{p['risk']}</td><td>{'yes' if p['requires_admin'] else 'no'}</td>"
        f"<td>{'Apply with exact undo' if p['exact_undo_supported'] else 'Plan only'}</td></tr>"
        for p in plan)
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            f"<title>DebloatForge plan - {profile_name}</title></head><body>"
            f"<h1>DebloatForge plan: {profile_name}</h1>"
            "<table border='1' cellspacing='0' cellpadding='4'>"
            "<tr><th>ID</th><th>Name</th><th>Category</th><th>Risk</th><th>Admin</th><th>Availability</th></tr>"
            f"{rows}</table></body></html>")

def pick_tweaks(args):
    if args.tweaks:
        return resolve_ids(args.tweaks.split(","))
    return resolve_profile(args.profile)

def main(argv=None):
    ap = argparse.ArgumentParser(prog="debloatforge", description="Local-first Windows debloat suite. Plan is the default dry run.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="list all tweaks")
    sub.add_parser("profiles", help="list profiles")
    for name in ("plan", "apply", "report"):
        p = sub.add_parser(name)
        p.add_argument("--profile", default=DEFAULT_PROFILE)
        p.add_argument("--tweaks", default="", help="comma list of tweak ids, overrides --profile")
        if name == "apply":
            p.add_argument("--yes", action="store_true", help="required: confirms real changes")
            p.add_argument("--no-restore-point", action="store_true")
        if name == "report":
            p.add_argument("--out", default="debloatforge-report.html")
    u = sub.add_parser("undo", help="undo the last apply (or --log PATH)")
    u.add_argument("--log", default="")
    e = sub.add_parser("export", help="export a profile as JSON")
    e.add_argument("--profile", default=DEFAULT_PROFILE); e.add_argument("--out", default="")
    args = ap.parse_args(argv)

    if args.cmd == "list":
        for t in load_catalog():
            availability = 'Apply' if t['id'] in recovery.OPERATIONS else 'Plan only'
            print(f"{t['id']:32} {t['category']:10} {t['risk']:6} {availability:9} {t['name']}")
        return 0
    if args.cmd == "profiles":
        for name, p in load_profiles().items():
            print(f"{name:8} {len(p['tweaks']):3} tweaks  {p['description']}")
        return 0
    if args.cmd == "export":
        data = {"profile": args.profile, "tweaks": [t["id"] for t in resolve_profile(args.profile)]}
        text = json.dumps(data, indent=2)
        if args.out: Path(args.out).write_text(text, encoding="utf-8")
        else: print(text)
        return 0
    if args.cmd in ("plan", "report"):
        tweaks = pick_tweaks(args); plan = make_plan(tweaks)
        if args.cmd == "plan":
            print(json.dumps({"profile": getattr(args, "profile", None), "count": len(plan), "plan": plan}, indent=2))
        else:
            Path(args.out).write_text(build_report(plan, args.profile), encoding="utf-8")
            print(f"report written: {args.out} ({len(plan)} tweaks)")
        return 0
    if args.cmd == "apply":
        if not args.yes:
            print("Refused: apply needs --yes. Run `plan` first to see the dry run.", file=sys.stderr); return 2
        if platform.system() != "Windows":
            print("Refused: apply runs on Windows only. Use `plan` on this OS.", file=sys.stderr); return 2
        try:
            tweaks = pick_tweaks(args)
            log_path, results = apply_tweaks(tweaks, restore_point=not args.no_restore_point)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"Apply stopped: {exc}", file=sys.stderr)
            return 1
        for r in results:
            if r["returncode"]:
                print(f"Apply stopped at {r['id']}: {r['error']}", file=sys.stderr)
        changed = sum(r.get("changed", False) for r in results)
        print(f"changed {changed}/{len(tweaks)}. undo log: {log_path}")
        return int(any(r["returncode"] for r in results))
    if args.cmd == "undo":
        if platform.system() != "Windows":
            print("Refused: undo runs on Windows only.", file=sys.stderr); return 2
        log = Path(args.log) if args.log else latest_undo_log()
        if not log:
            print("No undo log found.", file=sys.stderr); return 2
        try:
            results = undo_from_log(log)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            print(f"Undo stopped: {exc}", file=sys.stderr)
            return 1
        print(f"undid {len(results)} tweaks from {log}")
        return 0
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
