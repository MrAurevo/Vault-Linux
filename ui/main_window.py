# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

from gi.repository import Adw, Gtk

from suite_common.window_base import BaseMainWindow
from ui.pages.binds_page import BindsPage
from ui.pages.controller_page import ControllerPage
from ui.pages.saves_page import SavesPage
from ui.pages.versions_page import VersionsPage


class MainWindow(BaseMainWindow):
    def __init__(self, application: Adw.Application) -> None:
        super().__init__(
            application,
            default_page="saves",
            nav_items=[
                ("saves", "page_saves"),
                ("versions", "page_versions"),
                ("binds", "page_binds"),
                ("controller", "page_controller"),
            ],
            page_factory=self._factory,
        )

    def _factory(self, key: str) -> Gtk.Widget:
        if key == "saves":
            return SavesPage(self)
        if key == "versions":
            return VersionsPage(self)
        if key == "binds":
            return BindsPage(self)
        if key == "controller":
            return ControllerPage(self)
        raise KeyError(key)
