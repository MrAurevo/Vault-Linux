# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import hashlib
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from core.paths import data_dir


def backup_dir() -> Path:
    path = data_dir() / "backups"
    path.mkdir(parents=True, exist_ok=True)
    return path


def create_backup(name: str, paths: tuple[Path, ...]) -> Path:
    stamp = datetime.now(tz=UTC).strftime("%Y%m%d-%H%M%S")
    archive = backup_dir() / f"{name}-{stamp}.zip"
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root in paths:
            if root.is_file():
                zf.write(root, root.name)
                continue
            if not root.is_dir():
                continue
            for file in root.rglob("*"):
                if file.is_file():
                    zf.write(file, str(file.relative_to(root.parent)))
    return archive


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def list_backups() -> list[Path]:
    return sorted(backup_dir().glob("*.zip"), reverse=True)


def restore_backup(archive: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(destination)
