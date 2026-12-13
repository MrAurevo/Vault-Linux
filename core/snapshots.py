# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import re
import shutil
from datetime import UTC, datetime
from pathlib import Path

from core.paths import data_dir

_STAMP = r"\d{8}-\d{6}(?:-\d+)?"


def snapshots_dir() -> Path:
    path = data_dir() / "snapshots"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _unique_dest(label: str) -> Path:
    stamp = datetime.now(tz=UTC).strftime("%Y%m%d-%H%M%S")
    dest = snapshots_dir() / f"{label}-{stamp}"
    counter = 1
    while dest.exists():
        dest = snapshots_dir() / f"{label}-{stamp}-{counter}"
        counter += 1
    return dest


def create_snapshot(label: str, source: Path, keep: int = 5) -> Path:
    if not label or "/" in label or label in {".", ".."}:
        raise ValueError(f"Invalid snapshot label: {label!r}")
    dest = _unique_dest(label)
    if source.is_dir():
        shutil.copytree(source, dest, symlinks=True)
    elif source.is_file():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, dest / source.name)
    else:
        raise FileNotFoundError(str(source))
    _rotate(label, keep)
    return dest


def snapshots_for(label: str) -> list[Path]:
    """Snapshots of exactly this label (not of labels sharing the same prefix)."""
    pattern = re.compile(rf"^{re.escape(label)}-{_STAMP}$")
    matches = [p for p in snapshots_dir().iterdir() if p.is_dir() and pattern.match(p.name)]
    return sorted(matches, key=lambda p: p.stat().st_mtime_ns, reverse=True)


def _rotate(label: str, keep: int) -> None:
    for old in snapshots_for(label)[max(keep, 1):]:
        shutil.rmtree(old, ignore_errors=True)


def list_snapshots() -> list[Path]:
    return sorted(snapshots_dir().glob("*"), reverse=True)
