# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import zipfile
from pathlib import Path

import pytest

from core.backup import MANIFEST_NAME, create_backup, list_backups, restore_backup, restore_targets, sha256
from core.snapshots import create_snapshot, snapshots_for


def _saves(root: Path) -> tuple[Path, Path]:
    profiles = root / "Game" / "PlayerProfiles"
    savegames = root / "Game" / "Savegames"
    (profiles / "p1").mkdir(parents=True)
    (profiles / "p1" / "profile.lsf").write_text("profile-v1")
    (savegames / "slot1").mkdir(parents=True)
    (savegames / "slot1" / "save.lsv").write_text("save-v1")
    return profiles, savegames


def test_backup_restores_in_place_and_keeps_pre_restore_copy(tmp_path: Path) -> None:
    profiles, savegames = _saves(tmp_path / "fixture")
    archive = create_backup("bg3", (profiles, savegames))
    assert len(sha256(archive)) == 64
    assert set(restore_targets(archive)) == {profiles, savegames}

    (savegames / "slot1" / "save.lsv").write_text("save-v2-corrupted")
    (savegames / "slot2").mkdir()
    (savegames / "slot2" / "new.lsv").write_text("newer")

    safety = restore_backup(archive)

    assert (savegames / "slot1" / "save.lsv").read_text() == "save-v1"
    assert (profiles / "p1" / "profile.lsf").read_text() == "profile-v1"
    assert (savegames / "slot2" / "new.lsv").read_text() == "newer"  # restore never deletes
    assert safety is not None and safety.name.startswith("bg3-pre-restore-")
    with zipfile.ZipFile(safety) as zf:
        assert zf.read("Savegames/slot1/save.lsv") == b"save-v2-corrupted"


def test_restore_to_folder_extracts_inside_destination(tmp_path: Path) -> None:
    profiles, savegames = _saves(tmp_path / "fixture")
    archive = create_backup("bg3", (savegames,))
    dest = tmp_path / "elsewhere"
    assert restore_backup(archive, dest) is None  # empty destination: nothing to protect
    assert (dest / "Savegames" / "slot1" / "save.lsv").read_text() == "save-v1"
    assert not (dest / MANIFEST_NAME).exists()


def test_restore_rejects_path_traversal(tmp_path: Path) -> None:
    evil = tmp_path / "evil.zip"
    with zipfile.ZipFile(evil, "w") as zf:
        zf.writestr("../../escaped.txt", "x")
    dest = tmp_path / "dest"
    dest.mkdir()
    with pytest.raises(ValueError):
        restore_backup(evil, dest)
    assert not (tmp_path / "escaped.txt").exists()


def test_restore_manifest_entry_cannot_escape_root(tmp_path: Path) -> None:
    profiles, savegames = _saves(tmp_path / "fixture")
    archive = create_backup("bg3", (savegames,))
    with zipfile.ZipFile(archive, "a") as zf:
        zf.writestr("Savegames/../../../escaped.txt", "x")
    with pytest.raises(ValueError):
        restore_backup(archive, safety_backup=False)
    assert not (tmp_path / "escaped.txt").exists()


def test_legacy_archive_needs_destination(tmp_path: Path) -> None:
    legacy = tmp_path / "legacy.zip"
    with zipfile.ZipFile(legacy, "w") as zf:
        zf.writestr("Saves/a.sav", "a")
    assert restore_targets(legacy) == []
    with pytest.raises(ValueError):
        restore_backup(legacy)


def test_two_backups_same_second_do_not_overwrite(tmp_path: Path) -> None:
    profiles, savegames = _saves(tmp_path / "fixture")
    first = create_backup("bg3", (savegames,))
    second = create_backup("bg3", (savegames,))
    assert first != second and first.exists() and second.exists()
    assert len(list_backups()) == 2


def test_snapshot_rotation_does_not_touch_other_labels(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    (src / "f.sav").write_text("1")
    other = create_snapshot("custom-foo-bar", src, keep=1)
    for _ in range(3):
        create_snapshot("custom-foo", src, keep=2)
    assert other.exists()
    assert len(snapshots_for("custom-foo")) == 2
    assert snapshots_for("custom-foo-bar") == [other]


def test_snapshot_rejects_bad_label(tmp_path: Path) -> None:
    src = tmp_path / "src"
    src.mkdir()
    with pytest.raises(ValueError):
        create_snapshot("../x", src)


def test_help_names_the_real_backup_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    from core import i18n, paths
    from core.backup import backup_dir

    data = tmp_path / ".var" / "app" / paths.FLATPAK_ID / "data"
    monkeypatch.setenv("XDG_DATA_HOME", str(data))
    shown = f"~/{backup_dir().relative_to(tmp_path)}/"
    for lang in ("fr", "en"):
        i18n.set_language(lang)
        assert shown in i18n.t("saves_howto")
    i18n.set_language("fr")
