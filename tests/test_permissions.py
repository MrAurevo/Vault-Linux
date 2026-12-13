# SPDX-License-Identifier: GPL-3.0-or-later
"""Flatpak write access to Steam / external drives, write checks and the confirmation before restoring."""
from __future__ import annotations

import ast
import json
import os
from pathlib import Path

import pytest

from core.backup import create_backup, describe_error, list_backups, restore_backup
from suite_common.write_access import WriteDeniedError, check_writable, is_write_denied

ROOT = Path(__file__).resolve().parents[1]
APP_ID = "io.github.mraurevox.vault"
MANIFEST = ROOT / "packaging" / "flatpak" / f"{APP_ID}.json"

WRITABLE = {
    "xdg-data/Steam",
    "~/.steam",
    "~/.var/app/com.valvesoftware.Steam/data/Steam",
    "~/.var/app/com.valvesoftware.Steam/.local/share/Steam",
    "/run/media",
}
READ_ONLY = {"/mnt:ro", "/media:ro"}


def _filesystems() -> list[str]:
    args = json.loads(MANIFEST.read_text())["finish-args"]
    return [a.split("=", 1)[1] for a in args if a.startswith("--filesystem=")]


def test_manifest_grants_write_to_steam_and_removable_drives() -> None:
    fs = _filesystems()
    for path in WRITABLE:
        assert path in fs, path
        assert f"{path}:ro" not in fs, path


def test_manifest_keeps_the_rest_minimal() -> None:
    fs = _filesystems()
    assert READ_ONLY <= set(fs)
    for broad in ("host", "host-os", "host-etc", "/", "~/.var/app"):
        assert broad not in fs and f"{broad}:ro" not in fs and f"{broad}:rw" not in fs
    expected = {"home", "xdg-config/Mr-Aurevo-X:create"} | WRITABLE | READ_ONLY
    assert set(fs) == expected, set(fs) ^ expected


def _saves(root: Path) -> Path:
    saves = root / "compatdata" / "489830" / "Saves"
    saves.mkdir(parents=True)
    (saves / "slot1.ess").write_text("v1")
    return saves


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores directory permissions")
def test_restore_refused_on_read_only_target_writes_nothing(tmp_path: Path) -> None:
    saves = _saves(tmp_path / "steamapps")
    archive = create_backup("skyrim", (saves,))
    (saves / "slot1.ess").write_text("v2")
    saves.chmod(0o555)
    try:
        with pytest.raises(WriteDeniedError) as err:
            restore_backup(archive)
        assert is_write_denied(err.value)
        assert (saves / "slot1.ess").read_text() == "v2"  # untouched
        assert list_backups() == [archive]  # no "pre-restore" archive left behind
        message = describe_error(err.value)
        assert "Rien n'a été restauré" in message and str(saves) in message
    finally:
        saves.chmod(0o755)
    restore_backup(archive)  # writable again → restored
    assert (saves / "slot1.ess").read_text() == "v1"


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores directory permissions")
def test_restore_to_chosen_folder_checks_it_first(tmp_path: Path) -> None:
    saves = _saves(tmp_path / "src")
    archive = create_backup("legacy", (saves,))
    locked = tmp_path / "locked"
    locked.mkdir()
    locked.chmod(0o555)
    try:
        with pytest.raises(WriteDeniedError):
            restore_backup(archive, locked / "out")
        assert not (locked / "out").exists()
    finally:
        locked.chmod(0o755)
    check_writable(locked / "out")


def test_other_errors_keep_the_generic_wording() -> None:
    assert describe_error(ValueError("bad")).startswith("Erreur : ")


# --- confirmation before every restore -------------------------------------------------
WRITERS = {"restore_backup", "rmtree", "unlink", "rmdir"}


def _calls(tree: ast.AST) -> list[ast.Call]:
    return [n for n in ast.walk(tree) if isinstance(n, ast.Call)]


def _name(call: ast.Call) -> str:
    f = call.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")


def test_ui_restores_only_from_the_confirm_callback() -> None:
    tree = ast.parse((ROOT / "ui" / "pages" / "saves_page.py").read_text())
    methods = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    for name, fn in methods.items():
        if name not in {"_do_restore", "work"}:
            assert not ({_name(c) for c in _calls(fn)} & WRITERS), f"{name} restores without confirmation"
    assert "restore_backup" in {_name(c) for c in _calls(methods["_do_restore"])}
    refs = [c for c in _calls(tree) if _name(c) == "_do_restore"]
    confirms = [c for c in _calls(methods["_confirm_restore"]) if _name(c) == "confirm_destructive"]
    assert refs and len(confirms) == 1
    in_confirm = {id(c) for c in _calls(confirms[0])}
    assert all(id(r) in in_confirm for r in refs)
    # both restore paths (manifest and legacy archive) go through _confirm_restore
    restore_calls = {_name(c) for c in _calls(methods["_restore"])}
    assert "_confirm_restore" in restore_calls and "_do_restore" not in restore_calls


@pytest.mark.parametrize("page", ["versions_page.py", "binds_page.py", "controller_page.py"])
def test_other_pages_never_restore_or_delete_user_files(page: str) -> None:
    tree = ast.parse((ROOT / "ui" / "pages" / page).read_text())
    assert not ({_name(c) for c in _calls(tree)} & WRITERS)


def test_restore_runs_only_after_confirm(monkeypatch: pytest.MonkeyPatch) -> None:
    gi = pytest.importorskip("gi")
    gi.require_version("Gtk", "4.0")
    gi.require_version("Adw", "1")
    from ui.pages import saves_page as mod

    asked: list = []
    monkeypatch.setattr(mod, "confirm_destructive", lambda *a, **k: asked.append(a))
    page = mod.SavesPage.__new__(mod.SavesPage)
    page._window = None
    restored: list = []
    page._do_restore = lambda archive, dest, targets: restored.append(archive)  # type: ignore[method-assign]

    page._confirm_restore(Path("/b/skyrim.zip"), None, [Path("/s")])
    assert len(asked) == 1 and restored == []
    asked[0][4]()  # user clicks "Restore"
    assert restored == [Path("/b/skyrim.zip")]


MOUNTINFO = """\
1 0 0:30 / / rw,nosuid - tmpfs tmpfs rw,uid=1000
2 1 0:40 /home /home/u rw - btrfs /dev/sda2 rw
3 2 0:41 / /home/u/.var/app rw - tmpfs tmpfs rw
4 3 0:40 /home/.var/app/x /home/u/.var/app/x rw - btrfs /dev/sda2 rw
5 1 0:42 / /run/media/u/My\\040Disk rw - ntfs3 /dev/sdb1 rw
"""


def test_mount_type_lookup() -> None:
    from suite_common.write_access import _fs_type

    assert _fs_type(Path("/media/nothing"), MOUNTINFO) == "tmpfs"
    assert _fs_type(Path("/home/u/.local/share/Steam"), MOUNTINFO) == "btrfs"
    assert _fs_type(Path("/home/u/.var/app/other"), MOUNTINFO) == "tmpfs"
    assert _fs_type(Path("/home/u/.var/app/x/data"), MOUNTINFO) == "btrfs"
    assert _fs_type(Path("/run/media/u/My Disk/Saves"), MOUNTINFO) == "ntfs3"


def test_sandbox_tmpfs_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A folder the manifest does not expose lands on the sandbox tmpfs: writes would vanish."""
    from suite_common import write_access

    monkeypatch.setattr(write_access, "_in_sandbox", lambda: True)
    monkeypatch.setattr(write_access, "_fs_type", lambda p, m=None: "tmpfs")
    with pytest.raises(WriteDeniedError):
        check_writable(tmp_path / "not-exposed")
    monkeypatch.setattr(write_access, "_fs_type", lambda p, m=None: "btrfs")
    check_writable(tmp_path / "exposed")
