# Audit — Vault-Linux

Dépôt autonome tiré de `apps/vault` du monorepo `linux-flatpak-suite` (branche
`verif/linux-audit`, 2026-12-13) avec son historique (`git subtree split`). Le code partagé
(`infra/suite_common`) et le kit Uni-UI (`ui_kit/`) sont copiés dans le dépôt.

## Changements à la séparation

- `suite_common/` copié depuis `infra/suite_common` ; le manifest ne référence plus `../../infra`.
- Vérification des mises à jour (opt-in, désactivée par défaut) : cible `Mr-Aurevo-X/Vault-Linux` (au lieu de
  `linux-flatpak-releases`). Tant que le dépôt est privé ou sans release, le bouton affiche
  « Aucune release publiée pour le moment » ; la vérification au démarrage reste silencieuse.
- Tests de `suite_common` (mises à jour, VDF Steam) copiés dans `tests/`.
- Fichiers légaux GPL-3.0-or-later (LICENSE, LICENSE.fr.md, NOTICE, PRIVACY, SECURITY, TERMS,
  THIRD_PARTY_NOTICES, TRADEMARK) adaptés à l'app ; README en anglais.
- `packaging/build-flatpak.sh` produit `dist/io.github.mraurevox.vault.flatpak` ;
  `packaging/RELEASE_NOTES.md` : notes de la release en anglais.
- App-id inchangé (`io.github.mraurevox.vault`), chemins de configuration inchangés
  (`~/.var/app/…/config/Mr-Aurevo-X/linux-flatpak-suite/vault/`) : les données existantes restent.
- Publié le 2026-12-13 avec l'accord de l'utilisateur : dépôt public `Mr-Aurevo-X/Vault-Linux`, release `v1.2.0` (bundle Flatpak GNOME 51 uniquement). Aucun autre réglage GitHub modifié.

## Audit de la suite — Vault — saves, versions, configs Steam

**Vérifié** : 4 pages s'ouvrent (Saves avec BG3 factice détecté, Versions, Configs, Manette) ; sauvegarde/restauration/snapshots testés par pytest sur fixtures.

**Corrigé**
- **Manifest Flatpak invalide** (virgule finale) : le build de Vault échouait.
- **Restauration** : extrayait dans un dossier choisi à la main, sans confirmation, en écrasant les fichiers. Les archives contiennent maintenant un manifeste des chemins d'origine : « Restaurer… » remet les saves en place après confirmation, en archivant d'abord l'état actuel (`<jeu>-pre-restore-….zip`) ; anciennes archives : choix du dossier + confirmation. Traversée de chemin refusée, extraction en streaming, hors fil GTK.
- **Rotation des snapshots** : `glob("custom-foo-*")` supprimait aussi les snapshots de `custom-foo-bar`.
- Deux sauvegardes/snapshots dans la même seconde s'écrasaient ou plantaient.
- Erreur de snapshot : thread mort sans message.

## 1.2.1 — accès en écriture (décision de l'utilisateur, 2026-12-13)

- Manifest : `xdg-data/Steam`, `~/.steam`, `~/.var/app/com.valvesoftware.Steam/data/Steam`,
  `~/.var/app/com.valvesoftware.Steam/.local/share/Steam` et `/run/media` passent en écriture (plus `:ro`) :
  la restauration vers un prefix Proton (Skyrim, Elden Ring sous `steamapps/compatdata`) ou un disque externe
  fonctionne dans le Flatpak. `/mnt` et `/media` restent `:ro`. Pas de `host` ajouté ; `home` était déjà présent.
- Avant toute écriture, chaque cible est vérifiée (`suite_common/write_access.py`) : un chemin refusé donne un
  message clair (« Rien n'a été restauré : Vault n'a pas le droit d'écrire dans … ») avant la création de
  l'archive `pre-restore` et de tout fichier. Un chemin non exposé qui tombe sur le tmpfs du sandbox est refusé
  aussi (sinon l'écriture « réussissait » et disparaissait à la fermeture).
- Confirmation avant chaque restauration (archive avec manifeste ou ancienne archive) : déjà présente, désormais
  couverte par des tests. Les pages Versions, Configs et Manette ne font que copier vers le dossier de Vault.
- **Test réel** dans le Flatpak installé : sauvegarde puis restauration de fausses saves dans
  `steamapps/common/_claude_test_vault/` sous `~/.local/share/Steam`, via `~/.steam/root`, et dans la bibliothèque
  `/run/media/mraurevox/Linux/SteamLibrary` (archives écrites dans le dossier de test, pas dans les vraies
  sauvegardes) ; `/mnt` et `/media` → message clair. Dossiers de test supprimés ensuite.
