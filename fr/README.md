# Tri photo pour Stash

[English](../README.md) · [Sécurité](SECURITY.md) · [Historique](CHANGELOG.md) · [Licence MIT](../LICENSE)

**Masquez les aperçus vidéo dans Images et transformez vos séries numérotées en galeries.** Vérifiez les résultats avant de choisir. Le plugin démarre en lecture seule, sans filtre actif.

![Onglet Galeries avec trois séries proposées, leur taille et les boutons Examiner](../screenshots/series-fr.png)

*Un dossier, trois suggestions. Ces captures proviennent d’une instance Stash Docker isolée. Les images fictives sont floutées pour la démonstration.*

## Prise en main

Prévoyez **Stash 0.32.1**, une base SQLite locale et **Python 3.10 ou plus récent** accessible à Stash. L’image Docker officielle testée inclut Python. Aucun paquet pip à installer.

1. Ouvrez **Paramètres → Plugins → Plugins disponibles**. Activez le mode avancé si l’onglet est masqué.
2. Ajoutez une seule fois la source **NewLouwa** avec le chemin local `newlouwa`. Si la source commune figure déjà dans la liste, passez à l’étape suivante.

   ```text
   https://newlouwa.github.io/Stash-Plugins/index.yml
   ```

3. Sélectionnez **Photo Review / Tri photo**, cliquez sur **Installer** puis actualisez le navigateur. Cochez **Utiliser le français** et actualisez. Ouvrez le lien du plugin ou la page `/photo-review` sur votre serveur Stash.

## Essayer sans modifier la bibliothèque

1. Dans **Exclusions**, cliquez sur **Examiner** à côté de **Sprites**. Vérifiez les correspondances.
2. Cliquez sur **Visible · masquer**, puis **Ouvrir Photos**. Seule la liste principale des images change. Pour annuler, cliquez sur **Masqué · afficher**.
3. Dans **Galeries**, cliquez sur **Examiner** en face d’une série. Les noms `Solstice_001.jpg` à `Solstice_024.jpg` partagent par exemple un préfixe suivi d’un numéro. Parcourez les photos et modifiez le titre proposé.

![Série Solstice avec champ de titre et bouton de création désactivé](../screenshots/review-fr.png)

*Le bouton reste désactivé en lecture seule. La création d’une galerie associe les images sans déplacer les originaux.*

Pour créer la galerie, sauvegardez la base, activez **Autoriser les modifications** dans les paramètres du plugin, actualisez puis cliquez sur **Valider et créer**. Laissez la suppression désactivée. Vous pouvez ensuite revenir en lecture seule.

## Réglages et limites

| Commande | Effet |
| --- | --- |
| Exclusions | Chaque navigateur mémorise ses règles. Les noms de fichiers et de dossiers peuvent aussi correspondre à de vraies photos lors des futurs imports. Vérifiez particulièrement la règle Movies. |
| Galeries | Au moins cinq images admissibles dans un même dossier, avec une date ou un préfixe numéroté commun. La date peut être celle de l’import. Les images déjà classées dans d’autres galeries manuelles sont ignorées. |
| Utiliser le français | Change la langue du plugin pour toute l’instance après actualisation. L’anglais est la langue par défaut. |
| Désactiver les miniatures | Les liens restent accessibles. Le floutage des captures est propre à la démonstration. |
| Protections | Affiche les options de scan et de génération sans les modifier. |

**Supprimer une copie retire aussi sa fiche et ses associations.** Un sprite est une grille d’images qui sert à prévisualiser la vidéo. La vérification exige un seul fichier source, une vidéo correspondante unique, un sprite généré identique et un fichier de synchronisation VTT. La suppression exige une autorisation supplémentaire, une file de tâches vide et une confirmation saisie. Dans **Sauvegardes**, vous pouvez restaurer un fichier absent. Scannez ensuite son dossier et récupérez les métadonnées manuellement. Consultez les [précautions](SECURITY.md) avant toute suppression.

## Mise à jour et dépannage

- **Mettre à jour** depuis **Plugins installés → Rechercher les mises à jour → Photo Review → Mettre à jour**, puis actualiser.
- **Aucune mise à jour proposée ?** Vérifiez la source d’origine. Avant de changer de source, sauvegardez les réglages et les fichiers de récupération. Retirez l’ancien plugin selon sa méthode d’installation, puis utilisez la source commune. Gardez une seule copie de `photo_review`.
- **Aucune suggestion ?** Vérifiez les noms, le dossier et le nombre d’images. Si une création a été interrompue, actualisez et contrôlez le groupe avant de reprendre.
- **Le plugin ne démarre pas ?** Vérifiez que Python et la base SQLite sont accessibles à Stash. Sous Docker, conservez le dossier de configuration sur un volume persistant pour retrouver les sauvegardes.
- **Installation manuelle de secours** — Extrayez le [ZIP de la bêta](https://github.com/NewLouwa/StashPhotoReview/releases/download/v2.0.0-beta.1/photo_review.zip) dans un dossier `photo_review` dédié sous Plugins. Rechargez les plugins puis actualisez. Les mises à jour restent manuelles.

Tests d’intégration sur données fictives avec Stash 0.32.1 sous Windows, Linux x86-64 et Docker officiel x86-64. Le plugin lit le schéma interne de SQLite. Les autres versions, ARM, macOS, les proxys authentifiés et le stockage réseau restent à tester.

[Signaler un problème](https://github.com/NewLouwa/StashPhotoReview/issues) · [Contribuer](CONTRIBUTING.md)
