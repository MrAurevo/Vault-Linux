# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import shutil
from datetime import UTC, datetime
from pathlib import Path

from core.paths import data_dir


def snapshots_dir() -> Path:
    path = data_dir() / "snapshots"
    path.mkdir(parents=True, exist_ok=True)
    return path


def create_snapshot(label: str, source: Path, keep: int = 5) -> Path:
    stamp = datetime.now(tz=UTC).strftime("%Y%m%d-%H%M%S")
    dest = snapshots_dir() / f"{label}-{stamp}"
    if source.is_dir():
        shutil.copytree(source, dest)
    elif source.is_file():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest / source.name)
    else:
        raise FileNotFoundError(str(source))
    _rotate(label, keep)
    return dest


def _rotate(label: str, keep: int) -> None:
    matches = sorted(snapshots_dir().glob(f"{label}-*"), reverse=True)
    for old in matches[keep:]:
        if old.is_dir():
            shutil.rmtree(old, ignore_errors=True)


def list_snapshots() -> list[Path]:
    return sorted(snapshots_dir().glob("*"), reverse=True)
