# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations

from gi.repository import Adw, Gtk

from core import i18n
from suite_common.nav import SimpleNav
from suite_common.window_base import BaseMainWindow
from ui.pages.saves_page import SavesPage


class MainWindow(BaseMainWindow):
    def __init__(self, application: Adw.Application) -> None:
        nav = SimpleNav(
            [("saves", i18n.t("page_saves"))],
            on_selected=self.show_page,
            initial="saves",
        )
        super().__init__(
            application,
            default_page="saves",
            page_titles={"saves": i18n.t("page_saves")},
            page_factory=self._factory,
            nav_widget=nav,
        )

    def _factory(self, key: str) -> Gtk.Widget:
        if key == "saves":
            return SavesPage(self)
        raise KeyError(key)
