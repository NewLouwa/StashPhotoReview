# Photo Review for Stash

[Français](fr/README.md) · [Safety](SECURITY.md) · [Changes](CHANGELOG.md) · [MIT license](LICENSE)

**Keep video previews out of Images and turn numbered photos into galleries.** Review the matches first. The plugin starts in read-only mode, with all filters off.

![Galleries tab with three proposed series, image counts and Review buttons](screenshots/series.png)

*One folder, three suggestions. These screenshots use an isolated Stash Docker library with synthetic images blurred for the demo.*

## Get started

You need **Stash 0.32.1**, local SQLite and **Python 3.10+** available to Stash. The tested official Docker image includes Python. No pip packages are required.

1. Open **Settings → Plugins → Available Plugins**. Enable Advanced Mode if the tab is hidden.
2. Add the **NewLouwa** source once with local path `newlouwa`. Skip this step if the shared source is already listed.

   ```text
   https://newlouwa.github.io/Stash-Plugins/index.yml
   ```

3. Select **Photo Review / Tri photo**, click **Install** and refresh your browser. Open the link beside the plugin name or visit `/photo-review` on your Stash server.

## Try it without changing your library

1. In **Exclusions**, click **Review** beside **Sprites**. Check the matches before hiding anything.
2. Click **Visible · hide**, then **Open Images**. Only the main Images list changes. Choose **Hidden · show** to undo it.
3. Open **Galleries** and select **Review** beside a proposed series. For example, `Solstice_001.jpg` through `Solstice_024.jpg` share a numbered prefix. Inspect the photos and edit the suggested title.

![Solstice review with a title field and a disabled creation button](screenshots/review.png)

*The button stays disabled until you allow library changes. Creating a gallery links the images without moving the originals.*

To create the gallery, back up your database, enable **Enable library changes** in plugin settings, refresh and select **Confirm and create**. Leave deletion off. You can disable changes again immediately.

## Settings and limits

| Control | What to expect |
| --- | --- |
| Exclusions | Each browser remembers its own rules. Filenames and folder names can match real photos, including future imports. Review the broad Movies rule carefully. |
| Galleries | At least five eligible images in one folder with a shared date or numbered prefix. A filename date may be an import date. Images in other manual galleries are skipped. |
| Use French | Switches the whole plugin instance to French after a refresh. English is the default. |
| Disable thumbnails | Keeps links available. The blur in these illustrations is for the demo only. |
| Safeguards | Shows scan and generation defaults without changing them. |

**Deleting a copy also removes its record and associations.** A sprite is a grid of video frames used to preview playback. Only a single source copy matching a unique video, its generated sprite and a VTT timing file can pass verification. Deletion also requires a second opt-in, an empty job queue and typed confirmation. **Backups** can restore a missing file. Rescan its folder and recover metadata manually. Read [Safety](SECURITY.md) first.

## Update and troubleshoot

- **Update** from **Installed Plugins → Check for updates → Photo Review → Update**, then refresh.
- **No update offered?** Check the original package source. To switch from a manual or older source, back up settings and recovery files, remove the old plugin through its original installation method and install from the shared source. Keep only one copy of `photo_review`.
- **No suggestions?** Check the filename pattern, folder and minimum count. After an interrupted creation, refresh and review the incomplete group before resuming.
- **Cannot run the plugin?** Verify Python inside the Stash environment and read access to the SQLite database. Docker users should persist the configuration directory for recovery files.
- **Manual fallback** — Extract the [beta ZIP](https://github.com/NewLouwa/StashPhotoReview/releases/download/v2.0.0-beta.1/photo_review.zip) into a dedicated `photo_review` folder under Plugins. Reload plugins and refresh. Manual copies need manual updates.

Integration tested with synthetic media on Stash 0.32.1 for Windows, Linux x86-64 and official Docker x86-64. The plugin reads Stash’s internal SQLite schema. Other versions, ARM, macOS, authenticated proxies and network storage remain unverified.

[Report an issue](https://github.com/NewLouwa/StashPhotoReview/issues) · [Contribute](CONTRIBUTING.md)
