# Tri photo pour Stash

[English](../README.md) · [Sécurité](SECURITY.md) · [Historique](CHANGELOG.md) · [Licence MIT](../LICENSE)

Examinez les planches contact et les copies de sprites, masquez les images techniques et regroupez les séries de photos. Le plugin démarre en **lecture seule**. Les exclusions sont facultatives et propres au navigateur.

![Exclusions sur une bibliothèque fictive](../screenshots/exclusions.png)

## Installer la bêta

Prévoyez Stash 0.32.1, une base SQLite locale et **Python 3.10 ou plus récent** accessible à Stash. Aucune dépendance pip. Avec Docker, Python doit fonctionner dans le conteneur Stash. Le plugin interroge le schéma interne de la base en lecture seule. Une autre version de Stash peut nécessiter des adaptations.

1. Ouvrez Paramètres → Plugins. Activez le mode avancé si nécessaire.
2. Ajoutez une source en copiant l’adresse de [cet index](https://raw.githubusercontent.com/NewLouwa/StashPhotoReview/source/index.yml).
3. Installez **Photo Review**. Actualisez le navigateur et ouvrez le lien du plugin ou la page `/photo-review` sur votre instance.
4. L’anglais est activé par défaut. Cochez **Utiliser le français** dans les paramètres du plugin, puis actualisez la page. Le choix concerne toute l’instance.

Pour une installation manuelle, extrayez les quatre fichiers du ZIP dans le sous-dossier `photo_review` du dossier des plugins. Rechargez les plugins et actualisez la page. Évitez deux installations portant le même identifiant.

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
