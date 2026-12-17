# Photo Review for Stash

[Français](fr/README.md) · [Safety](SECURITY.md) · [Changes](CHANGELOG.md) · [MIT](LICENSE)

Review contact sheets and sprite copies, control what appears in Images, and turn numbered photo series into galleries. The plugin starts in **read-only mode**. All exclusions are opt-in and stored in your browser.

![Photo Review with a synthetic library](screenshots/exclusions.png)

## Install the beta

Use Stash 0.32.1 with a local SQLite database and **Python 3.10 or newer** available to Stash. No pip dependencies. In Docker, Python must run inside the Stash container. This release uses Stash’s internal database schema for read-only queries. Other Stash versions may require changes.

1. Open Settings → Plugins. Enable Advanced Mode if the tab is hidden.
2. Add a package source using [this index](https://raw.githubusercontent.com/NewLouwa/StashPhotoReview/source/index.yml). Copy the link address into the source URL field.
3. Install **Photo Review**. Reload the browser and open the link beside the plugin name, or visit `/photo-review` on the Stash server.
4. English is the default. Enable **Use French** in plugin settings and refresh the page to switch the whole instance to French.

For manual installation, extract the four files from `photo_review.zip` into a dedicated `photo_review` directory inside your plugin folder. Reload plugins and refresh the browser. Avoid installing two copies with the same ID.

## Review your library

- **Exclusions** previews matches in pages of 24. Toggle each rule separately. Rules use filenames and folder names, including future imports. They can match real photos. Only the main Images list is filtered.
- **Sprites** lists names ending in `_sprite.jpg`. Review the file before making any change. The plugin requires a single source file, one matching video stem, an identical generated JPEG and a corresponding VTT with sprite coordinates. Ambiguous matches are blocked.
- **Galleries** groups at least five eligible images per folder by a date in the filename or a common prefix followed by a number. Dates may reflect an import. Review every group before creating it. The originals stay in place. Existing manual galleries are excluded. A partial operation can be resumed after refresh.
- **Safeguards** displays the configured defaults for generation and scanning. Missing values appear as unspecified.
- **Backups** restores an original file to its former path if that path is free. Scan its folder afterwards. Metadata and associations require manual recovery.

## Changes and recovery

Back up the library and database first. Enable **Enable library changes** for gallery creation and recovery. Sprite deletion requires a second setting, **Allow verified copy deletion**, an empty job queue and a typed confirmation. Keep both settings off on shared or untrusted instances. Read [the safety notes](SECURITY.md) before use.

## Development

Run `python -m unittest discover -s tests`, `node --check src/review.js` and `python build.py`. The build creates a ZIP and a checksum index under `dist/`. Use disposable media and a separate database for integration tests. [Contribution guide](CONTRIBUTING.md).
