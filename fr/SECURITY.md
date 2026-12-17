# Sécurité et signalement

[English](../SECURITY.md) · [Accueil](README.md)

Utilisez cette bêta sur une instance de confiance sauvegardée. Les utilisateurs ayant accès au plugin peuvent invoquer les actions activées. Le plugin lit les métadonnées avec une connexion SQLite en lecture seule, utilise GraphQL en local et consulte les chemins configurés. Il ne transmet aucune statistique externe.

Gardez les deux options d’écriture désactivées pendant l’évaluation. Évitez les scans, renommages et autres modifications simultanées. Le verrou interne et le contrôle de la file ne bloquent pas les opérations des autres applications.

La suppression exige un seul fichier source admissible. Elle retire la fiche et ses associations après sauvegarde du fichier et d’un relevé de métadonnées dans `photo-review-state`, à côté de la configuration Stash. Le plugin demande à Stash de conserver les fichiers générés. Protégez les sauvegardes avec les permissions du serveur. Elles peuvent contenir des informations privées et n’expirent pas automatiquement. Gardez une sauvegarde indépendante de la base. La restauration ne remplace aucun fichier et ne recrée ni les liens ni les identifiants.

Signalez les problèmes sensibles en privé via GitHub si possible. N’affichez aucun nom, chemin, cookie, clé, fiche ou média privé dans un ticket. Utilisez des exemples fictifs.
