# SPDX-License-Identifier: GPL-3.0-or-later
"""Detect Steam save locations (MVP) + user-added folders."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from core import settings as app_settings


@dataclass(frozen=True)
class SaveTarget:
    game_id: str
    name: str
    paths: tuple[Path, ...]


def _expand(path: str) -> Path:
    return Path(path).expanduser()


KNOWN: tuple[SaveTarget, ...] = (
    SaveTarget(
        "bg3",
        "Baldur's Gate 3",
        (
            _expand("~/.local/share/Larian Studios/Baldur's Gate 3/PlayerProfiles"),
            _expand("~/.local/share/Larian Studios/Baldur's Gate 3/Savegames"),
        ),
    ),
    SaveTarget(
        "skyrim",
        "Skyrim Special Edition",
        (_expand("~/.steam/steam/steamapps/compatdata/489830/pfx/drive_c/users/steamuser/My Documents/My Games/Skyrim Special Edition/Saves"),),
    ),
    SaveTarget(
        "elden",
        "Elden Ring",
        (_expand("~/.steam/steam/steamapps/compatdata/1245620/pfx/drive_c/users/steamuser/AppData/Roaming/EldenRing"),),
    ),
)


def _custom_targets() -> list[SaveTarget]:
    cfg = app_settings.load_settings()
    raw = cfg.get("custom_targets")
    if not isinstance(raw, list):
        return []
    out: list[SaveTarget] = []
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        game_id = str(entry.get("id") or "").strip()
        name = str(entry.get("name") or game_id or "Custom").strip()
        paths_raw = entry.get("paths")
        if not game_id or not isinstance(paths_raw, list):
            continue
        paths = tuple(_expand(str(p)) for p in paths_raw if str(p).strip())
        if paths:
            out.append(SaveTarget(game_id, name, paths))
    return out


def add_custom_target(name: str, folder: Path) -> SaveTarget:
    folder = folder.expanduser().resolve()
    if not folder.is_dir():
        raise ValueError(f"Not a directory: {folder}")
    slug = f"custom-{folder.name.lower().replace(' ', '-')}"
    cfg = app_settings.load_settings()
    raw = cfg.get("custom_targets")
    items: list[dict[str, object]] = list(raw) if isinstance(raw, list) else []
    for entry in items:
        if isinstance(entry, dict) and str(entry.get("id") or "") == slug:
            paths = entry.get("paths")
            path_strs = [str(p) for p in paths] if isinstance(paths, list) else []
            if str(folder) not in path_strs:
                path_strs.append(str(folder))
            entry["paths"] = path_strs
            entry["name"] = name or entry.get("name") or folder.name
            app_settings.save_settings(cfg)
            return SaveTarget(slug, str(entry["name"]), tuple(_expand(p) for p in path_strs))
    items.append({"id": slug, "name": name or folder.name, "paths": [str(folder)]})
    cfg["custom_targets"] = items
    app_settings.save_settings(cfg)
    return SaveTarget(slug, name or folder.name, (folder,))


def list_targets() -> list[SaveTarget]:
    found: list[SaveTarget] = []
    for target in KNOWN:
        existing = tuple(p for p in target.paths if p.exists())
        if existing:
            found.append(SaveTarget(target.game_id, target.name, existing))
    for target in _custom_targets():
        existing = tuple(p for p in target.paths if p.exists())
        if existing:
            found.append(SaveTarget(target.game_id, target.name, existing))
    return found
