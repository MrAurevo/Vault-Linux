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

**Reste** : dans le Flatpak, `xdg-data/Steam` et `/run/media` sont en lecture seule, donc une restauration vers un prefix Proton (cibles Skyrim/Elden Ring sous `steamapps/compatdata`) échouera ; Le manifest monte `xdg-data/Steam:ro` et `/run/media:ro` : vérifié dans le sandbox, ces dossiers sont en lecture seule. Passer ces montages en écriture élargit le sandbox ; non modifié, décision produit à prendre.
