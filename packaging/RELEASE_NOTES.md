# Vault 1.2.0

First release from the standalone `Vault-Linux` repository. Flatpak only: download
`io.github.mraurevox.vault.flatpak`, check its SHA-256, then
`flatpak install --user -y ./io.github.mraurevox.vault.flatpak` (needs `org.gnome.Platform//51` from Flathub).

Same application ID as before (`io.github.mraurevox.vault`): your settings and data are kept.

## Changes

- New app icon (SVG, with 128/256/512 px PNG).
- Sidebar: rows are always repainted (avoids drawing trails with GTK 4.24 GPU renderers).
- README: the app is marked as beta.
- Restore puts files back in their original folders, after zipping the current files (`-pre-restore`), with a confirmation; archive entries outside the target are rejected.
- Snapshot rotation keeps only the snapshots of the exact label.
- The update check (manual, or at startup if you turn it on; off by default) now looks at the
  releases of `Mr-Aurevo-X/Vault-Linux`.
- GNOME 51 runtime. Licensed GPL-3.0-or-later; privacy, security and terms documents added.
