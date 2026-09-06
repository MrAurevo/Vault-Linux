# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations
from suite_common.i18n_base import set_language as _set, language as _lang, t as _t

_STRINGS: dict[str, dict[str, str]] = {
    "page_saves": {"fr": "Sauvegardes", "en": "Saves"},
    "vault_intro": {
        "fr": "Backup zip horodaté des dossiers de save détectés (BG3, Skyrim SE, Elden Ring).",
        "en": "Timestamped zip backup for detected save folders (BG3, Skyrim SE, Elden Ring).",
    },
    "no_saves": {"fr": "Aucune save détectée", "en": "No saves detected"},
    "backup": {"fr": "Sauvegarder", "en": "Backup"},
    "restore": {"fr": "Restaurer vers…", "en": "Restore to…"},
    "pick_game": {"fr": "Sélectionnez un jeu.", "en": "Select a game."},
    "pick_backup": {"fr": "Sélectionnez une archive.", "en": "Select a backup archive."},
    "backups_label": {"fr": "Archives récentes", "en": "Recent backups"},
    "restored_to": {"fr": "Restauré vers {path}", "en": "Restored to {path}"},
}


def set_language(lang: str) -> None:
    _set(lang)


def language() -> str:
    return _lang()


def t(key: str, **kwargs: object) -> str:
    code = _lang()
    entry = _STRINGS.get(key, {})
    if key in entry:
        text = entry.get(code) or entry.get("fr") or key
        return text.format(**kwargs) if kwargs else text
    return _t(key, **kwargs)
