# Photo Review for Stash

[Français](fr/README.md) · [Safety](SECURITY.md) · [Changes](CHANGELOG.md) · [MIT](LICENSE)

Review contact sheets and sprite copies, control what appears in Images, and turn numbered photo series into galleries. The plugin starts in **read-only mode**. All exclusions are opt-in and stored in your browser.

![Photo Review in Docker with synthetic data and hidden thumbnails](screenshots/exclusions.png)

## Install or update

Use Stash 0.32.1 with local SQLite and Python 3.10+ available to Stash. No pip packages are needed. In Docker, Python must be available **inside the container**. The official x86-64 image tested here already includes it.

1. In **Settings → Plugins → Available Plugins**, add the shared source **NewLouwa** once. Set the local path to `newlouwa` and paste the URL below. Skip this step if you already use this source.

   ```text
   https://newlouwa.github.io/Stash-Plugins/index.yml
   ```

2. Select **Photo Review / Tri photo**, click **Install**, then refresh the browser.
3. Open the link beside the plugin name or visit `/photo-review`. Enable **Use French** and refresh for French across the instance.

**Updates** — In **Installed Plugins**, check for updates, select Photo Review, click **Update** and refresh. If the tab is hidden, enable Advanced Mode.

**Already installed?** Keep a single copy of `photo_review`. An installation from the previous source keeps its original source. Back up your Stash configuration, plugin settings and recovery files before switching. Remove only the previous plugin via its original installation method, then install from the shared source. Keep private builds separate.

**Manual fallback** — Extract the [release ZIP](https://github.com/NewLouwa/StashPhotoReview/releases/download/v2.0.0-beta.1/photo_review.zip) into a dedicated `photo_review` folder under Plugins, reload plugins and refresh. Manual copies require manual updates.

Tested on Stash 0.32.1 for Windows, Linux x86-64 and official Docker x86-64. The plugin reads the internal SQLite schema, which may change between releases.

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
