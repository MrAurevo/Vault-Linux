# Vault 1.2.1

Flatpak only: download `io.github.mraurevox.vault.flatpak`, check its SHA-256, then
`flatpak install --user -y ./io.github.mraurevox.vault.flatpak` (needs `org.gnome.Platform//51` from Flathub).

Same application ID (`io.github.mraurevox.vault`): your settings and data are kept.

## Changes

- Steam folders (`~/.local/share/Steam`, `~/.steam`, Flatpak Steam data) and removable drives under `/run/media` are now writable from the Flatpak, so restoring saves into a Proton prefix or onto an external drive works there (it failed before with a read-only error). Each restore still asks for confirmation and archives the current files first (`-pre-restore`).
- If a folder is still refused (`/mnt`, `/media`, or a drive mounted read-only), Vault checks every target before writing and shows a clear message; nothing is half-restored and no `-pre-restore` archive is left behind.
