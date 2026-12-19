# Changelog

## [2.0.0] - 2026-12-19

- Default to the reversible profile in CLI and UI. Clearly mark other catalog entries plan-only.

- Refuse Apply if a requested Windows restore point cannot be verified.
- Verify the Windows checkpoint and restore a prior DWORD and absent value in an isolated Windows 11 guest using an application-owned fixture key. No host settings were changed.
- Use a data-only undo journal for seven per-user DWORD settings, restore the actual previous values, and reject unsupported selections and legacy script logs.

## [1.1.0] - 2026-12-19

### Added
- Dark Mode in the desktop UI, with a Light/Dark toggle saved between runs. Dark is the default.
- Tweaks sorted into nested categories in the UI list: Category, then Risk, then tweak.
- Progress bar with percent for Apply and Undo runs.
- Undo button in the UI toolbar for the last run. It is disabled when no undo log exists.
- Core grouping helper and progress callbacks for Apply and Undo.

### Changed
- Desktop UI rebuilt around the nested category list.

### Deprecated
- None.

### Removed
- None.

### Fixed
- None.

### Security
- No change to Apply safety rules.

## [1.0.0] - 2026-12-19

### Added
- 50-tweak catalog with apply and undo PowerShell for each tweak.
- Profiles: light, game, work, max.
- CLI: list, profiles, plan, apply, report, export, undo.
- Tkinter desktop UI with dry-run plan view.
- Undo logs and restore point before apply.

### Changed
- None.

### Deprecated
- None.

### Removed
- None.

### Fixed
- None.

### Security
- Apply is opt-in with --yes, Windows-only, and never runs during plan.
