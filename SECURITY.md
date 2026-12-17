# Safety and reporting

[Français](fr/SECURITY.md) · [Home](README.md)

Use this beta only on trusted, backed-up Stash instances. Users with plugin access can invoke enabled operations. The plugin reads image metadata through a read-only SQLite connection, calls the local Stash GraphQL service, and uses the configured media paths. It has no external analytics.

Leave both write settings disabled while evaluating. Do not scan, rename files, edit associations or run other writers during changes. The plugin serializes its own writes, but cannot lock other applications. A queue check cannot prevent every race.

Deletion applies only to a single matching source file. It removes the Stash record and associations after backing up the bytes and a metadata snapshot in `photo-review-state` beside the server config. The plugin asks Stash to retain generated files. Backups can contain sensitive names and content. Protect the directory with server permissions. There is no automatic expiry. Keep an independent database backup. Restore never overwrites a file and does not recreate links or IDs.

For sensitive issues, contact the maintainer privately through GitHub if available. Do not publish logs with names, paths, cookies, API keys, library records or private media. Use synthetic examples in public issues.
