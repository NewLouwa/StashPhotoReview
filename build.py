"""Build only the allowlisted plugin files and a Stash package index."""

import hashlib
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

root = Path(__file__).resolve().parent
out = root / "dist"
out.mkdir(exist_ok=True)
package = out / "photo_review.zip"
version = "2.0.0-beta.1"
assert "version: " + version in (root / "src/photo_review.yml").read_text(
    encoding="utf8"
)
with ZipFile(package, "w") as bundle:
    for name in ("photo_review.yml", "review.py", "review.css", "review.js", "LICENSE"):
        source = root / name if name == "LICENSE" else root / "src" / name
        data = source.read_bytes().replace(b"\r\n", b"\n")
        info = ZipInfo(name)
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        bundle.writestr(info, data, compress_type=ZIP_DEFLATED)
digest = hashlib.sha256(package.read_bytes()).hexdigest()
(out / "index.yml").write_text(
    f'''- id: photo_review
  name: Photo Review
  metadata:
    description: Review image exclusions, sprite copies and suggested galleries. Requires Python 3.10+.
  version: "{version}"
  date: "2026-12-17 00:00:00"
  path: photo_review.zip
  sha256: {digest}
  requires: []
''',
    encoding="utf8",
)
print(digest)
