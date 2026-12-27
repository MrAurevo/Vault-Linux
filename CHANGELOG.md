# Changelog — Vault

## 1.2.2 — 2026-12-27

- A folder added by hand no longer disappears from the list after changing page or language.
- The Steam status message follows the interface language.
- Update check: keeps working after the repository moves from `Mr-Aurevo-X` to `MrAurevo`. Only links to this app's own releases under these two owners are accepted.
- The title bar shows the app name and its version. The author is displayed as Mr-Aurevo.
- The update button uses an icon that every theme has.

## 1.2.1 — 2026-12-13

- Steam folders (`~/.local/share/Steam`, `~/.steam`, Flatpak Steam data) and removable drives under `/run/media` are now writable from the Flatpak, so restoring saves into a Proton prefix or onto an external drive works there (it failed before with a read-only error). Each restore still asks for confirmation and archives the current files first (`-pre-restore`).
- If a folder is still refused (`/mnt`, `/media`, or a drive mounted read-only), Vault checks every target before writing and shows a clear message; nothing is half-restored and no `-pre-restore` archive is left behind.

## 1.2.0 — 2026-12-13

First release from the standalone `Vault-Linux` repository.

- New app icon (SVG, with 128/256/512 px PNG).
- Sidebar: rows are always repainted (avoids drawing trails with GTK 4.24 GPU renderers).
- README: the app is marked as beta.
- Restore puts files back in their original folders, after zipping the current files (`-pre-restore`), with a confirmation; archive entries outside the target are rejected.
- Snapshot rotation keeps only the snapshots of the exact label.
- The update check (manual, or at startup if you turn it on; off by default) now looks at the
  releases of `Mr-Aurevo-X/Vault-Linux`.
- GNOME 51 runtime. Licensed GPL-3.0-or-later; privacy, security and terms documents added.

## 1.1.1

Part of the former `linux-flatpak-suite` monorepo (not released separately).
