# SPDX-License-Identifier: GPL-3.0-or-later
from __future__ import annotations
from suite_common.i18n_base import set_language as _set, language as _lang, t as _t

_STRINGS: dict[str, dict[str, str]] = {
    "page_saves": {"fr": "Sauvegardes", "en": "Saves"},
    "vault_intro": {
        "fr": "Sauvegarde locale de dossiers de saves (zip horodaté). N'efface rien sur Steam — copie seulement.",
        "en": "Local backup of save folders (timestamped zip). Does not delete anything on Steam — copy only.",
    },
    "saves_howto": {
        "fr": "① Sélectionne un jeu (liste connue ou « Ajouter un dossier »). ② Sauvegarder → archive dans ~/.var/app/io.github.mraurevox.vault/data/Mr-Aurevo-X/linux-flatpak-suite/vault/backups/. ③ Restaurer → choisis une archive puis le dossier cible.",
        "en": "① Select a game (known list or Add folder). ② Backup → archive in ~/.var/app/io.github.mraurevox.vault/data/Mr-Aurevo-X/linux-flatpak-suite/vault/backups/. ③ Restore → pick archive then target folder.",
    },
    "no_saves": {
        "fr": "Aucune save connue trouvée — utilise « Ajouter un dossier » pour pointer vers ton dossier de saves.",
        "en": "No known save found — use Add folder to point to your save directory.",
    },
    "backup": {"fr": "Sauvegarder", "en": "Backup"},
    "restore": {"fr": "Restaurer…", "en": "Restore…"},
    "cancel": {"fr": "Annuler", "en": "Cancel"},
    "confirm_restore_title": {"fr": "Restaurer cette sauvegarde ?", "en": "Restore this backup?"},
    "confirm_restore_body": {
        "fr": "{archive}\n\nLes fichiers seront écrits vers :\n{paths}\n\nLes fichiers existants portant le même nom seront remplacés. L'état actuel est d'abord archivé (« pre-restore ») pour pouvoir revenir en arrière. Fermez le jeu avant de continuer.",
        "en": "{archive}\n\nFiles will be written to:\n{paths}\n\nExisting files with the same name are replaced. The current state is archived first (\"pre-restore\") so you can roll back. Close the game before continuing.",
    },
    "restore_confirm_btn": {"fr": "Restaurer", "en": "Restore"},
    "restored_safety": {
        "fr": "Restauré. État précédent archivé : {name}",
        "en": "Restored. Previous state archived: {name}",
    },
    "pick_game": {"fr": "Sélectionnez un jeu.", "en": "Select a game."},
    "pick_backup": {"fr": "Sélectionnez une archive.", "en": "Select a backup archive."},
    "backup_selected": {"fr": "Archive sélectionnée : {name}", "en": "Selected backup: {name}"},
    "backups_label": {"fr": "Archives récentes", "en": "Recent backups"},
    "restored_to": {"fr": "Restauré vers {path}", "en": "Restored to {path}"},
    "add_folder": {"fr": "Ajouter un dossier…", "en": "Add folder…"},
    "folder_added": {"fr": "Dossier ajouté : {name}", "en": "Folder added: {name}"},
    "page_versions": {"fr": "Versions", "en": "Versions"},
    "versions_intro": {
        "fr": "Snapshots rotatifs : copie complète d'un dossier (ex. saves) avec historique local — pas un backup Steam cloud.",
        "en": "Rotating snapshots: full copy of a folder (e.g. saves) with local history — not Steam cloud backup.",
    },
    "pick_folder": {"fr": "Choisir un dossier…", "en": "Choose folder…"},
    "snapshot": {"fr": "Créer snapshot", "en": "Create snapshot"},
    "snapshot_done": {"fr": "Snapshot : {path}", "en": "Snapshot: {path}"},
    "page_binds": {"fr": "Configs", "en": "Configs"},
    "page_controller": {"fr": "Manette", "en": "Controller"},
    "binds_intro": {
        "fr": "Copie de sauvegarde des dossiers Steam userdata et config (paramètres, raccourcis). Lecture seule depuis l'installation Steam détectée.",
        "en": "Backup copy of Steam userdata and config folders (settings, shortcuts). Read-only from detected Steam install.",
    },
    "controller_intro": {
        "fr": "Sauvegarde du fichier de configuration manette Steam.",
        "en": "Backup Steam controller config file.",
    },
    "binds_hint": {"fr": "Les sauvegardes sont stockées localement.", "en": "Backups are stored locally."},
    "refresh": {"fr": "Actualiser", "en": "Refresh"},
    "no_steam": {"fr": "Installation Steam non trouvée.", "en": "Steam installation not found."},
    "no_controller": {
        "fr": "Fichier configset_controller.vdf non trouvé.",
        "en": "configset_controller.vdf file not found.",
    },
    "backed_up": {"fr": "Sauvegardé vers {path}", "en": "Backed up to {path}"},
    "error": {"fr": "Erreur : {message}", "en": "Error: {message}"},
    "write_denied": {
        "fr": "Rien n'a été restauré : Vault n'a pas le droit d'écrire dans {path}. Le Flatpak autorise l'écriture dans votre dossier personnel, les dossiers Steam (~/.local/share/Steam, ~/.steam, Steam Flatpak) et /run/media ; /mnt et /media restent en lecture seule. Vérifiez aussi que le disque est monté en écriture.",
        "en": "Nothing was restored: Vault may not write to {path}. The Flatpak can write to your home folder, the Steam folders (~/.local/share/Steam, ~/.steam, Flatpak Steam) and /run/media; /mnt and /media stay read-only. Also check that the drive is mounted read-write.",
    },
}


def set_language(lang: str) -> None:
    _set(lang)


def language() -> str:
    return _lang()


def t(key: str, **kwargs: object) -> str:
    code = _lang()
    entry = _STRINGS.get(key, {})
    if entry:
        text = entry.get(code) or entry.get("fr") or key
        return text.format(**kwargs) if kwargs else text
    return _t(key, **kwargs)
