# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import threading
from pathlib import Path

from gi.repository import Adw, GLib, Gtk

from core import i18n
from core.bindings import backup_target, list_config_targets


class BindsPage(Gtk.Box):
    def __init__(self, window: Adw.ApplicationWindow) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self._window = window
        self.set_margin_top(16)
        self.set_margin_bottom(16)
        self.set_margin_start(16)
        self.set_margin_end(16)
        self.set_vexpand(True)

        intro = Gtk.Label(label=i18n.t("binds_intro"))
        intro.set_wrap(True)
        intro.set_xalign(0)
        self.append(intro)

        refresh = Gtk.Button(label=i18n.t("refresh"))
        refresh.connect("clicked", self._refresh)
        self.append(refresh)

        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scroll.set_vexpand(True)
        self._list = Gtk.ListBox()
        self._list.add_css_class("boxed-list")
        self._list.set_selection_mode(Gtk.SelectionMode.NONE)
        scroll.set_child(self._list)
        self.append(scroll)

        self._status = Gtk.Label(label=i18n.t("binds_hint"))
        self._status.set_wrap(True)
        self._status.set_xalign(0)
        self._status.add_css_class("dim-label")
        self.append(self._status)

        self._refresh(None)

    def _refresh(self, _btn: Gtk.Button | None) -> None:
        while child := self._list.get_first_child():
            self._list.remove(child)
        targets = list_config_targets()
        if not targets:
            self._status.set_text(i18n.t("no_steam"))
            return
        self._status.set_text(i18n.t("binds_hint"))
        for target in targets:
            row = Adw.ActionRow(title=target.label, subtitle=str(target.path))
            btn = Gtk.Button(label=i18n.t("backup"))
            btn.add_css_class("suggested-action")
            btn.connect("clicked", self._backup, target.label, target.path)
            row.add_suffix(btn)
            row.set_activatable(False)
            self._list.append(row)

    def _backup(self, _btn: Gtk.Button, label: str, path: Path) -> None:
        def work() -> str:
            try:
                dest = backup_target(path, label)
                return str(dest)
            except Exception as exc:  # noqa: BLE001
                return f"error:{exc}"

        def done(result: str) -> None:
            if result.startswith("error:"):
                self._status.set_text(i18n.t("error", message=result[6:]))
            else:
                self._status.set_text(i18n.t("backed_up", path=result))

        def thread_main() -> None:
            result = work()
            GLib.idle_add(done, result)

        threading.Thread(target=thread_main, daemon=True).start()
