# DebloatForge

Local-first Windows debloat suite. Offline. Stdlib only. Safe by default.

Plan is a dry run. Apply needs `--yes`, runs on Windows only, writes an undo log first, and creates a restore point unless you say no.

## Features
- 50 curated tweaks in `catalog.json`: telemetry, ads, privacy, search, Explorer, gaming, updates, system.
- 4 profiles in `profiles.json`: `light` (safe only), `game`, `work`, `max`.
- Every tweak has an undo command. Undo runs in reverse order.
- HTML plan report for review before any change.
- Desktop UI (Tkinter) plus full CLI. Same core, same safety rules.
- Dark Mode, nested category list, progress bar, and an Undo button in the desktop UI.
- No network use. No telemetry. No silent changes.

## Install
1. Get Python 3.10 or newer.
2. Download the release zip and unzip it.
3. Open a terminal in the folder.
4. Run `python debloatforge.py profiles`.

## Commands
```
python debloatforge.py list
python debloatforge.py profiles
python debloatforge.py plan --profile game
python debloatforge.py plan --tweaks disable-copilot,disable-telemetry
python debloatforge.py report --profile work --out report.html
python debloatforge.py export --profile light
python debloatforge.py apply --profile light --yes
python debloatforge.py apply --profile light --yes --no-restore-point
python debloatforge.py undo
python debloatforge_gui.py
```

## Good to know
- Run the terminal as admin for HKLM tweaks. Per-user tweaks need no admin.
- Some tweaks need a restart. The plan marks them.
- Undo logs live in `~/.debloatforge/undo/`.

## License
MIT
