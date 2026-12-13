# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from core.paths import data_dir
from suite_common.write_access import check_writable, denied_path, is_write_denied

MANIFEST_NAME = ".vault-manifest.json"


def backup_dir() -> Path:
    path = data_dir() / "backups"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _unique_archive(name: str) -> Path:
    stamp = datetime.now(tz=UTC).strftime("%Y%m%d-%H%M%S")
    archive = backup_dir() / f"{name}-{stamp}.zip"
    counter = 1
    while archive.exists():
        archive = backup_dir() / f"{name}-{stamp}-{counter}.zip"
        counter += 1
    return archive


def create_backup(name: str, paths: tuple[Path, ...]) -> Path:
    """Zip save folders/files. Records each root's original path to allow restore in place."""
    archive = _unique_archive(name)
    roots: list[dict[str, str]] = []
    used: set[str] = set()
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root in paths:
            if not root.exists():
                continue
            arc_root = root.name
            counter = 1
            while arc_root in used:
                arc_root = f"{root.name}-{counter}"
                counter += 1
            used.add(arc_root)
            roots.append({"arc": arc_root, "path": str(root), "kind": "file" if root.is_file() else "dir"})
            if root.is_file():
                zf.write(root, arc_root)
                continue
            for file in sorted(root.rglob("*")):
                if file.is_file() and not file.is_symlink():
                    zf.write(file, f"{arc_root}/{file.relative_to(root).as_posix()}")
        zf.writestr(MANIFEST_NAME, json.dumps({"version": 1, "name": name, "roots": roots}, indent=2))
    return archive


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def list_backups() -> list[Path]:
    return sorted(backup_dir().glob("*.zip"), key=lambda p: p.stat().st_mtime_ns, reverse=True)


def read_manifest(archive: Path) -> dict | None:
    with zipfile.ZipFile(archive) as zf:
        try:
            data = json.loads(zf.read(MANIFEST_NAME).decode("utf-8"))
        except KeyError:
            return None
    if not isinstance(data, dict) or not isinstance(data.get("roots"), list):
        return None
    return data


def restore_targets(archive: Path) -> list[Path]:
    """Original locations a backup restores to (empty for legacy archives without manifest)."""
    manifest = read_manifest(archive)
    if manifest is None:
        return []
    return [Path(str(r["path"])) for r in manifest["roots"] if isinstance(r, dict) and r.get("path")]


def _safe_member_target(base: Path, member: str) -> Path:
    pure = PurePosixPath(member)
    if pure.is_absolute() or ".." in pure.parts or not pure.parts:
        raise ValueError(f"Unsafe archive path: {member}")
    target = (base / Path(*pure.parts)).resolve()
    base_resolved = base.resolve()
    if target != base_resolved and base_resolved not in target.parents:
        raise ValueError(f"Unsafe archive path: {member}")
    return target


def _extract_member(zf: zipfile.ZipFile, member: zipfile.ZipInfo, target: Path) -> None:
    if member.is_dir():
        target.mkdir(parents=True, exist_ok=True)
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with zf.open(member) as src, target.open("wb") as dst:
        shutil.copyfileobj(src, dst, 1024 * 1024)


def restore_backup(archive: Path, destination: Path | None = None, *, safety_backup: bool = True) -> Path | None:
    """Restore a backup.

    destination=None restores every root to its recorded original path (manifest required).
    With a destination, the archive content is extracted inside it.
    Before anything is overwritten, the current state is zipped as "<name>-pre-restore"
    (returned) so a wrong restore can be undone.
    """
    manifest = read_manifest(archive)
    if destination is None:
        if manifest is None:
            raise ValueError("Legacy backup without manifest: choose a destination folder")
        mapping = {
            str(r["arc"]): Path(str(r["path"]))
            for r in manifest["roots"]
            if isinstance(r, dict) and r.get("arc") and r.get("path")
        }
        existing = tuple(p for p in mapping.values() if p.exists())
        label = str(manifest.get("name") or archive.stem)
    else:
        mapping = {}
        existing = (destination,) if destination.exists() and any(destination.iterdir()) else ()
        label = archive.stem
    # Every target must be writable before anything is archived or written:
    # a read-only mount fails here, with a clear error and nothing half-restored.
    for target in (mapping.values() if destination is None else (destination,)):
        check_writable(target)
    safety: Path | None = None
    if safety_backup and existing:
        safety = create_backup(f"{label}-pre-restore", existing)
    with zipfile.ZipFile(archive) as zf:
        for member in zf.infolist():
            if member.filename == MANIFEST_NAME:
                continue
            if destination is not None:
                destination.mkdir(parents=True, exist_ok=True)
                _extract_member(zf, member, _safe_member_target(destination, member.filename))
                continue
            head, _, rest = member.filename.partition("/")
            original = mapping.get(head)
            if original is None:
                raise ValueError(f"Archive entry not in manifest: {member.filename}")
            if not rest:
                # single-file root
                original.parent.mkdir(parents=True, exist_ok=True)
                _extract_member(zf, member, original)
                continue
            original.mkdir(parents=True, exist_ok=True)
            _extract_member(zf, member, _safe_member_target(original, rest))
    return safety


def describe_error(exc: BaseException) -> str:
    """User-facing text for a failed restore (clear wording when writing is refused)."""
    from core import i18n

    if is_write_denied(exc):
        return i18n.t("write_denied", path=denied_path(exc))
    return i18n.t("error", message=str(exc))
