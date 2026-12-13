# Changelog — Vault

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
