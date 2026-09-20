# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import threading
from pathlib import Path

from gi.repository import Adw, GLib, Gtk

from core import i18n
from core.backup import create_backup, list_backups, restore_backup, sha256
from core.saves import add_custom_target, list_targets
from suite_common.compat import select_folder


class SavesPage(Gtk.Box):
    def __init__(self, window: Adw.ApplicationWindow) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self._window = window
        self._selected_index: int | None = None
        self._targets_list: list = []
        self.set_margin_top(12)
        self.set_margin_bottom(12)
        self.set_margin_start(12)
        self.set_margin_end(12)

        intro = Gtk.Label(label=i18n.t("vault_intro"))
        intro.set_wrap(True)
        intro.set_xalign(0)
        self.append(intro)

        howto = Gtk.Label(label=i18n.t("saves_howto"))
        howto.set_wrap(True)
        howto.set_xalign(0)
        howto.add_css_class("dim-label")
        self.append(howto)

        self._games_list = Gtk.ListBox()
        self._games_list.add_css_class("boxed-list")
        self._games_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self._games_list.connect("row-selected", self._on_game_selected)
        self._refresh_games()
        self.append(self._games_list)

        actions = Gtk.Box(spacing=8)
        backup_btn = Gtk.Button(label=i18n.t("backup"))
        backup_btn.add_css_class("suggested-action")
        backup_btn.connect("clicked", self._backup)
        restore_btn = Gtk.Button(label=i18n.t("restore"))
        restore_btn.connect("clicked", self._restore)
        add_btn = Gtk.Button(label=i18n.t("add_folder"))
        add_btn.connect("clicked", self._add_folder)
        actions.append(backup_btn)
        actions.append(restore_btn)
        actions.append(add_btn)
        self.append(actions)

        self._status = Gtk.Label(label="")
        self._status.set_xalign(0)
        self._status.add_css_class("dim-label")
        self.append(self._status)

        backups_label = Gtk.Label(label=i18n.t("backups_label"))
        backups_label.set_halign(Gtk.Align.START)
        self.append(backups_label)
        self._backups_list = Gtk.ListBox()
        self._backups_list.add_css_class("boxed-list")
        self._backups_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self._backups_list.connect("row-selected", self._on_backup_selected)
        self._refresh_backups()
        self.append(self._backups_list)

    def _on_backup_selected(self, _list: Gtk.ListBox, row: Gtk.ListBoxRow | None) -> None:
        if row is None:
            return
        archive = getattr(row, "backup_path", None)
        if isinstance(archive, Path):
            self._status.set_text(i18n.t("backup_selected", name=archive.name))

    def _targets(self):
        return {t.game_id: t for t in self._targets_list}

    def _refresh_games(self) -> None:
        while child := self._games_list.get_first_child():
            self._games_list.remove(child)
        self._targets_list = list_targets()
        if not self._targets_list:
            self._games_list.append(Adw.ActionRow(title=i18n.t("no_saves")))
            return
        for target in self._targets_list:
            row = Adw.ActionRow(title=target.name, subtitle=str(len(target.paths)) + " path(s)")
            self._games_list.append(row)

    def _refresh_backups(self) -> None:
        while child := self._backups_list.get_first_child():
            self._backups_list.remove(child)
        for backup in list_backups()[:10]:
            row = Adw.ActionRow(title=backup.name, subtitle=str(backup.parent))
            self._backups_list.append(row)
            row.backup_path = backup  # type: ignore[attr-defined]

    def _on_game_selected(self, _list: Gtk.ListBox, row: Gtk.ListBoxRow | None) -> None:
        if row is None:
            self._selected_index = None
            return
        index = row.get_index()
        if 0 <= index < len(self._targets_list):
            self._selected_index = index

    def _backup(self, _btn: Gtk.Button) -> None:
        if self._selected_index is None:
            self._status.set_text(i18n.t("pick_game"))
            return
        target = self._targets_list[self._selected_index]

        def work() -> None:
            try:
                archive = create_backup(target.game_id, target.paths)
                digest = sha256(archive)
                GLib.idle_add(self._status.set_text, f"{archive.name} SHA-256 {digest[:16]}…")
                GLib.idle_add(self._refresh_backups)
            except Exception as exc:  # noqa: BLE001
                GLib.idle_add(self._status.set_text, str(exc))

        threading.Thread(target=work, daemon=True).start()

    def _restore(self, _btn: Gtk.Button) -> None:
        row = self._backups_list.get_selected_row()
        if row is None:
            self._status.set_text(i18n.t("pick_backup"))
            return
        archive = getattr(row, "backup_path", None)
        if not isinstance(archive, Path):
            return

        def on_path(dest: Path) -> None:
            try:
                restore_backup(archive, dest)
                self._status.set_text(i18n.t("restored_to", path=str(dest)))
            except Exception as exc:  # noqa: BLE001
                self._status.set_text(str(exc))

        select_folder(self._window, on_path)

    def _add_folder(self, _btn: Gtk.Button) -> None:
        def on_path(dest: Path) -> None:
            try:
                target = add_custom_target(dest.name, dest)
                self._refresh_games()
                self._status.set_text(i18n.t("folder_added", name=target.name))
            except Exception as exc:  # noqa: BLE001
                self._status.set_text(str(exc))

        select_folder(self._window, on_path)
