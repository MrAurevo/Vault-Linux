# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from core.paths import config_dir
from suite_common.steam_library import steam_root


@dataclass(frozen=True)
class ConfigTarget:
    label: str
    path: Path


def list_config_targets() -> list[ConfigTarget]:
    targets: list[ConfigTarget] = []
    root = steam_root()
    if root is None:
        return targets
    userdata = root / "userdata"
    if userdata.is_dir():
        targets.append(ConfigTarget("Steam userdata", userdata))
    config = root / "config"
    if config.is_dir():
        targets.append(ConfigTarget("Steam config", config))
    controller = config / "configset_controller.vdf"
    if controller.is_file():
        targets.append(ConfigTarget("Controller bindings", controller))
    return targets


def backup_target(target: Path, label: str) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    safe = label.lower().replace(" ", "-")
    dest = config_dir() / "backups" / f"{safe}-{stamp}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if target.is_dir():
        shutil.copytree(target, dest, dirs_exist_ok=True)
    elif target.is_file():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(target, dest / target.name)
    else:
        raise FileNotFoundError(str(target))
    return dest
