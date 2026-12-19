"""Data-only undo for a fixed set of reversible per-user registry values."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import platform
import secrets
import subprocess
import tempfile

ROOT = r"SOFTWARE\Microsoft\Windows\CurrentVersion"
DELIVERY = ROOT + r"\ContentDeliveryManager"
EXPLORER = ROOT + r"\Explorer\Advanced"
# No paths, value names, commands, or desired values are supplied by the journal.
OPERATIONS = {
    "disable-advertising-id": (ROOT + r"\AdvertisingInfo", "Enabled", 0),
    "disable-tips": (DELIVERY, "SubscribedContent-338393Enabled", 0),
    "disable-app-suggestions": (DELIVERY, "SilentInstalledAppsEnabled", 0),
    "disable-lock-screen-ads": (DELIVERY, "RotatingLockScreenEnabled", 0),
    "disable-tailored-experiences": (ROOT + r"\Privacy", "TailoredExperiencesWithDiagnosticDataEnabled", 0),
    "show-file-extensions": (EXPLORER, "HideFileExt", 0),
    "show-hidden-files": (EXPLORER, "Hidden", 1),
}


class Registry:
    def __init__(self):
        import winreg
        self.reg = winreg
        whoami = Path(os.environ["SystemRoot"]) / "System32" / "whoami.exe"
        result = subprocess.run([str(whoami), "/user", "/fo", "csv", "/nh"],
                                check=True, capture_output=True, timeout=10)
        sid = result.stdout.strip().rsplit(b",", 1)[-1].strip(b'"').decode("ascii")
        if not sid.startswith("S-1-"):
            raise OSError("Could not identify the current Windows user.")
        self.owner = [platform.node(), sid]

    def _open(self, target, writable=False):
        r = self.reg
        # Use an existing key only: missing keys/parents are never created or removed.
        target_access = r.KEY_QUERY_VALUE | (r.KEY_SET_VALUE if writable else 0)
        return r.OpenKey(r.HKEY_CURRENT_USER, target[0], 0,
                         target_access | r.KEY_WOW64_64KEY)

    def read(self, target, writable=False):
        r = self.reg
        with self._open(target, writable) as key:
            try:
                data, kind = r.QueryValueEx(key, target[1])
            except FileNotFoundError:
                return None
        if kind != r.REG_DWORD or not is_value(data):
            raise ValueError("Cannot capture prior state: expected a DWORD registry value.")
        return data

    def write(self, target, data):
        r = self.reg
        with self._open(target, True) as key:
            if data is None:
                r.DeleteValue(key, target[1])
            else:
                r.SetValueEx(key, target[1], 0, r.REG_DWORD, data)


def is_value(data):
    return type(data) is int and 0 <= data <= 0xFFFFFFFF


def save(path, log):
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         delete=False) as stream:
            tmp = Path(stream.name)
            json.dump(log, stream, indent=2)
            stream.flush()
            os.fsync(stream.fileno())
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate field in undo journal.")
        result[key] = value
    return result


def load(path):
    with path.open(encoding="utf-8") as stream:
        raw = stream.read(65537)
    if len(raw) > 65536:
        raise ValueError("Undo journal is too large.")
    log = json.loads(raw, object_pairs_hook=unique_fields)
    if (not isinstance(log, dict) or set(log) != {"version", "owner", "entries"}
            or type(log["version"]) is not int or log["version"] != 2):
        raise ValueError("Unsupported undo journal. Older executable-script logs are not run.")
    entries = log["entries"]
    if not isinstance(entries, list) or len(entries) > len(OPERATIONS):
        raise ValueError("Invalid undo journal entries.")
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"id", "before", "desired", "state"}:
            raise ValueError("Invalid undo journal entry.")
        tid = entry["id"]
        if (not isinstance(tid, str) or tid not in OPERATIONS or tid in seen
                or (entry["before"] is not None and not is_value(entry["before"]))
                or not is_value(entry["desired"]) or entry["desired"] != OPERATIONS[tid][2]
                or entry["before"] == entry["desired"]
                or entry["state"] not in ("pending", "applied", "restored")):
            raise ValueError("Unknown or invalid undo journal entry.")
        seen.add(tid)
    return log


def prepare(tweaks, registry):
    ids = [t["id"] for t in tweaks]
    if not ids or len(set(ids)) != len(ids):
        raise ValueError("Select one or more distinct tweaks.")
    unsupported = [tid for tid in ids if tid not in OPERATIONS]
    if unsupported:
        raise ValueError("No exact undo support; nothing applied. Remove: " + ", ".join(unsupported))
    registry = registry if registry is not None else Registry()
    captured = {}
    for tid in ids:
        try:
            captured[tid] = registry.read(OPERATIONS[tid], writable=True)
        except (OSError, ValueError) as exc:
            raise ValueError(f"Could not capture {tid}; nothing applied. {exc}") from exc
    return registry, captured


def apply(prepared, undo_dir, on_progress):
    registry, captured = prepared
    path = Path(undo_dir)
    path.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    path = path / f"undo-{stamp}-{secrets.token_hex(8)}.json"
    log = {"version": 2, "owner": registry.owner, "entries": []}
    save(path, log)
    results = []
    for index, (tid, before) in enumerate(captured.items(), 1):
        target = OPERATIONS[tid]
        desired = target[2]
        try:
            if registry.read(target, writable=True) != before:
                raise ValueError("Value changed since preflight. Nothing changed for this tweak.")
            if before != desired:
                entry = {"id": tid, "before": before, "desired": desired, "state": "pending"}
                log["entries"].append(entry)
                save(path, log)
                registry.write(target, desired)
                if registry.read(target) != desired:
                    raise ValueError("Could not verify the write.")
                entry["state"] = "applied"
                save(path, log)
        except (OSError, ValueError) as exc:
            results.append({"id": tid, "returncode": 1, "error": str(exc)})
            break
        results.append({"id": tid, "returncode": 0, "changed": before != desired})
        if on_progress:
            on_progress(index, len(captured), tid)
    return path, results


def undo(path, registry, on_progress):
    path = Path(path)
    log = load(path)
    if any(e["state"] == "pending" for e in log["entries"]):
        raise ValueError("The run was interrupted or a write failed. Inspect the journal before "
                         "making further changes; automatic undo did not change anything.")
    registry = registry if registry is not None else Registry()
    if log["owner"] != registry.owner:
        raise ValueError("This undo journal belongs to a different Windows machine or user.")
    entries = [e for e in reversed(log["entries"]) if e["state"] == "applied"]
    # Check the entire batch before undoing any value; preserve subsequent user changes.
    for entry in entries:
        if registry.read(OPERATIONS[entry["id"]], writable=True) != entry["desired"]:
            raise ValueError(f"Value changed after apply: {entry['id']}. Nothing restored.")
    results = []
    for index, entry in enumerate(entries, 1):
        tid = entry["id"]
        target = OPERATIONS[tid]
        if registry.read(target, writable=True) != entry["desired"]:
            raise ValueError(f"Value changed during undo: {tid}. See journal for prior results.")
        entry["state"] = "pending"
        save(path, log)
        registry.write(target, entry["before"])
        if registry.read(target) != entry["before"]:
            raise ValueError(f"Could not verify restoration of {tid}. See journal.")
        entry["state"] = "restored"
        save(path, log)
        results.append({"id": tid, "returncode": 0})
        if on_progress:
            on_progress(index, len(entries), tid)
    return results
