# SPDX-License-Identifier: GPL-3.0-or-later
"""Detect Steam save locations (MVP)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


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


def list_targets() -> list[SaveTarget]:
    found: list[SaveTarget] = []
    for target in KNOWN:
        existing = tuple(p for p in target.paths if p.exists())
        if existing:
            found.append(SaveTarget(target.game_id, target.name, existing))
    return found
