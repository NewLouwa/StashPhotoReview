# Tri photo pour Stash

[English](../README.md) · [Sécurité](SECURITY.md) · [Historique](CHANGELOG.md) · [Licence MIT](../LICENSE)

Examinez les planches contact et les copies de sprites, masquez les images techniques et regroupez les séries de photos. Le plugin démarre en **lecture seule**. Les exclusions sont facultatives et propres au navigateur.

![Tri photo dans Docker avec données fictives et miniatures masquées](../screenshots/exclusions-fr.png)

## Installer ou mettre à jour

Prévoyez Stash 0.32.1, une base SQLite locale et Python 3.10 ou plus récent accessible à Stash. Aucun paquet pip à installer. Sous Docker, Python doit être présent **dans le conteneur**. L’image officielle x86-64 testée l’inclut déjà.

1. Dans **Paramètres → Plugins → Plugins disponibles**, ajoutez une seule fois la source commune **NewLouwa**. Indiquez `newlouwa` comme chemin local et collez l’adresse ci-dessous. Si vous avez déjà cette source, passez à l’étape suivante.

   ```text
   https://newlouwa.github.io/Stash-Plugins/index.yml
   ```

2. Sélectionnez **Photo Review / Tri photo**, cliquez sur **Installer** puis actualisez le navigateur.
3. Ouvrez le lien du plugin ou la page `/photo-review`. Pour passer toute l’instance en français, cochez **Utiliser le français** puis actualisez.

**Mises à jour** — Dans **Plugins installés**, recherchez les mises à jour, sélectionnez Photo Review, cliquez sur **Mettre à jour** puis actualisez. Activez le mode avancé si l’onglet est masqué.

**Déjà installé ?** Gardez une seule copie de `photo_review`. Une installation depuis l’ancienne source y reste rattachée. Sauvegardez la configuration de Stash, les réglages du plugin et les sauvegardes de restauration avant de changer de source. Retirez uniquement l’ancien plugin par sa méthode d’installation d’origine, puis installez-le depuis la source commune. Gardez les variantes privées séparées.

**Installation manuelle de secours** — Extrayez le [ZIP de la bêta](https://github.com/NewLouwa/StashPhotoReview/releases/download/v2.0.0-beta.1/photo_review.zip) dans un sous-dossier `photo_review` du dossier des plugins. Rechargez les plugins et actualisez le navigateur. Les mises à jour restent manuelles.

Tests réalisés sur Stash 0.32.1 sous Windows, Linux x86-64 et Docker officiel x86-64. Le plugin lit le schéma interne de SQLite qui peut évoluer selon la version.

## Examiner la bibliothèque

- **Exclusions** affiche les résultats par pages de 24. Chaque règle est indépendante. Les noms de fichiers et de dossiers peuvent aussi correspondre à des photos, y compris lors de futurs imports. Seule la liste Images principale est filtrée.
- **Sprites** liste les noms en `_sprite.jpg`. La vérification exige un seul fichier source, une vidéo correspondante unique, un JPEG généré identique et un VTT avec coordonnées. Les cas ambigus sont bloqués.
- **Galeries** regroupe au moins cinq images par dossier, par date dans le nom ou par préfixe numéroté. La date peut être celle de l’import. Vérifiez chaque groupe. Les originaux restent en place. Les galeries manuelles sont exclues. Actualisez pour reprendre un groupe incomplet.
- **Protections** indique les options par défaut de génération et de scan. Les valeurs absentes sont signalées.
- **Sauvegardes** restaure un fichier si son emplacement est libre. Scannez ensuite son dossier. Les métadonnées et les associations se restaurent manuellement.

## Modifications et récupération

Sauvegardez les fichiers et la base. Activez **Autoriser les modifications** pour créer des galeries ou restaurer des fichiers. La suppression exige aussi **Autoriser la suppression des copies vérifiées**, une file de tâches vide et une confirmation saisie. Laissez ces deux réglages désactivés sur une instance partagée ou non fiable. Consultez [les recommandations de sécurité](SECURITY.md).

## Développement

Exécutez `python -m unittest discover -s tests`, `node --check src/review.js` et `python build.py`. Le ZIP et l’index sont produits dans `dist/`. Utilisez une base séparée et des médias fictifs. [Guide de contribution](CONTRIBUTING.md).
