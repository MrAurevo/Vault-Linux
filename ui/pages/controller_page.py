# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import threading

from gi.repository import Adw, GLib, Gtk

from core import i18n
from core.bindings import backup_target
from suite_common.steam_library import controller_config_path


class ControllerPage(Gtk.Box):
    def __init__(self, window: Adw.ApplicationWindow) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=16)
        self._window = window
        self.set_margin_top(16)
        self.set_margin_bottom(16)
        self.set_margin_start(16)
        self.set_margin_end(16)
        self.set_vexpand(True)

        intro = Gtk.Label(label=i18n.t("controller_intro"))
        intro.set_wrap(True)
        intro.set_xalign(0)
        self.append(intro)

        self._path_row = Adw.ActionRow(title="configset_controller.vdf", subtitle="")
        self._path_row.set_activatable(False)
        self.append(self._path_row)

        backup_btn = Gtk.Button(label=i18n.t("backup"))
        backup_btn.add_css_class("suggested-action")
        backup_btn.connect("clicked", self._backup)
        self.append(backup_btn)

        self._status = Gtk.Label(label="")
        self._status.set_wrap(True)
        self._status.set_xalign(0)
        self._status.add_css_class("dim-label")
        self.append(self._status)

        self._refresh()

    def _refresh(self) -> None:
        path = controller_config_path()
        if path is None:
            self._path_row.set_subtitle(i18n.t("no_controller"))
            return
        self._path_row.set_subtitle(str(path))

    def _backup(self, _btn: Gtk.Button) -> None:
        path = controller_config_path()
        if path is None:
            self._status.set_text(i18n.t("no_controller"))
            return

        def work() -> str:
            try:
                dest = backup_target(path, "controller")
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
