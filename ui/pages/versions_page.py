# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

import threading
from pathlib import Path

from gi.repository import Adw, GLib, Gtk

from core import i18n
from core.snapshots import create_snapshot, list_snapshots
from suite_common.compat import select_folder


class VersionsPage(Gtk.Box):
    def __init__(self, window: Adw.ApplicationWindow) -> None:
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self._window = window
        self._source: Path | None = None
        self.set_margin_top(12)
        self.set_margin_bottom(12)
        self.set_margin_start(12)
        self.set_margin_end(12)

        intro = Gtk.Label(label=i18n.t("versions_intro"))
        intro.set_wrap(True)
        intro.set_xalign(0)
        self.append(intro)

        pick = Gtk.Button(label=i18n.t("pick_folder"))
        pick.connect("clicked", lambda *_: select_folder(self._window, self._on_folder))
        self.append(pick)

        snap = Gtk.Button(label=i18n.t("snapshot"))
        snap.add_css_class("suggested-action")
        snap.connect("clicked", self._snapshot)
        self.append(snap)

        self._status = Gtk.Label(label="")
        self._status.set_xalign(0)
        self.append(self._status)

        self._list = Gtk.ListBox()
        self._list.add_css_class("boxed-list")
        self.append(self._list)
        self._refresh()

    def _on_folder(self, path: Path) -> None:
        self._source = path
        self._status.set_text(str(path))

    def _refresh(self) -> None:
        while child := self._list.get_first_child():
            self._list.remove(child)
        for path in list_snapshots():
            self._list.append(Adw.ActionRow(title=path.name, subtitle=str(path)))

    def _snapshot(self, _btn: Gtk.Button) -> None:
        if not self._source:
            self._status.set_text(i18n.t("pick_folder"))
            return
        label = self._source.name.replace(" ", "-").lower()

        source = self._source

        def work() -> str:
            try:
                dest = create_snapshot(label, source)
            except Exception as exc:  # noqa: BLE001
                return i18n.t("error", message=str(exc))
            return i18n.t("snapshot_done", path=str(dest))

        def done(result: str) -> None:
            self._status.set_text(result)
            self._refresh()

        def thread_main() -> None:
            result = work()
            GLib.idle_add(done, result)

        threading.Thread(target=thread_main, daemon=True).start()
