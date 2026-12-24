<h1 align="center">DebloatForge</h1>
<p align="center"><strong>Review Windows adjustments before making changes.</strong></p>
<p align="center">Local-first dry-run plans, exact reversible operations, and desktop or CLI access.</p>

<div align="center">

[English](README.md) · [Español](docs/i18n/README.es.md) · [Français](docs/i18n/README.fr.md) · [Deutsch](docs/i18n/README.de.md) · [Italiano](docs/i18n/README.it.md) · [Português (Brasil)](docs/i18n/README.pt-BR.md) · [Polski](docs/i18n/README.pl.md) · [日本語](docs/i18n/README.ja.md) · [简体中文](docs/i18n/README.zh-Hans.md)

[![Release](https://img.shields.io/github/v/release/SeanShaffer88/DebloatForge?label=release)](https://github.com/SeanShaffer88/DebloatForge/releases/latest) · [![Build checks](https://github.com/SeanShaffer88/DebloatForge/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/SeanShaffer88/DebloatForge/actions/workflows/ci.yml) · [![Platform](https://img.shields.io/badge/platform-Windows%20/%20Python%203.10%2B-blue)](README.md) · [![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

[Release ZIP](https://github.com/SeanShaffer88/DebloatForge/releases/download/v2.0.0/DebloatForge-v2.0.0.zip) · [Release notes](https://github.com/SeanShaffer88/DebloatForge/releases/tag/v2.0.0)

</div>

Current stable **2.0.0**. 50 catalog entries, seven currently support exact Apply/Undo; other entries and non-reversible profiles are plan-only. Python 3.10+; no network or telemetry. Apply requires explicit confirmation and stops if its requested restore point cannot be verified. Review the plan and its safety limits before applying.

The linked localized quick guides are machine-assisted and await native-language review. The English documentation remains the detailed reference; translated documentation does not promise a localized application interface.

Local-first Windows debloat suite. Offline. Stdlib only. Safe by default.

Plan is a dry run. Apply needs `--yes`, runs on Windows only, requires exact undo support for every selected tweak, and stops if the requested restore point cannot be verified.

## Features
- 50 curated tweaks in `catalog.json`: telemetry, ads, privacy, search, Explorer, gaming, updates, system.
- The default profile, `reversible`, contains seven tweaks with exact undo support. The `light`, `game`, `work`, and `max` profiles are plan-only reference sets.
- Seven per-user registry tweaks currently support Apply and data-only Undo. Other entries are plan-only. Undo runs in reverse order and does not run scripts from logs.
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
python debloatforge.py apply --profile reversible --yes
python debloatforge.py undo
python debloatforge_gui.py
```

## Good to know
- The supported Apply IDs are: disable-advertising-id, disable-tips, disable-app-suggestions, disable-lock-screen-ads, disable-tailored-experiences, show-file-extensions, and show-hidden-files. Plan marks these with exact_undo_supported. An existing registry key and a DWORD or absent value are required. Apply rejects a mixed selection rather than silently applying part of a profile.
- Restore points require System Protection and sufficient permissions. Windows may decline a new checkpoint after a recent one. Apply stops instead of silently treating the previous checkpoint as new. The --no-restore-point flag skips only the Windows checkpoint, not the exact undo requirement.
- Undo records the former DWORD or its absence, and refuses logs from a different machine/user or values changed after Apply. It does not recreate keys, run legacy script logs, or automatically replay a journal with a pending write. Keep older logs as records; if a write was interrupted, inspect the recorded prior and desired values before making further changes.
- The registry and journal are not one transaction. Do not run concurrent DebloatForge operations or edit the same settings while a run is active.
- Some tweaks need a restart. The plan marks them.
- Undo logs live in `~/.debloatforge/undo/`.

## License
MIT
