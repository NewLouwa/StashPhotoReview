import sys
import unittest
import sqlite3
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import review as r


class Tests(unittest.TestCase):
    def test_grouping(self):
        self.assertEqual(r.group_key("City_013.jpg"), "city")
        self.assertEqual(r.group_key("IMG_20240229_122344.jpg"), "2024-02-29")
        for name in [
            "test_sprite.jpg",
            "0001.jpg",
            "test_20250229.jpg",
            "show.mp4.webp",
        ]:
            self.assertFalse(r.group_key(name))

    def test_folders(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript("""create table files(id,parent_folder_id,basename,zip_file_id);
            create table images_files(image_id,file_id);
            create table galleries_images(gallery_id,image_id);
            create table galleries(id,folder_id,code,title);""")
            for i in range(9):
                db.execute(
                    "insert into files values(?,?,?,null)",
                    (i, 1 + i // 5, f"City_{i}.jpg"),
                )
                db.execute("insert into images_files values(?,?)", (i, i))
            (a,) = r.groups(db)
            self.assertEqual(a["ids"], list(range(5)))
            db.execute("insert into images_files values(0,6)")
            self.assertFalse(r.groups(db))

    def test_safe_default(self):
        for action in ("delete", "create", "restore"):
            with self.assertRaises(r.Refused):
                r.run(None, dict(action=action), {}, {}, [])

    def test_paths(self):
        with tempfile.TemporaryDirectory() as root:
            base = Path(root).resolve()
            store = base / "media"
            store.mkdir()
            cfg = base / "config.yml"
            cfg.touch()
            g = dict(
                stashes=[dict(path=str(store))],
                configFilePath=str(cfg),
                generatedPath=str(store / "generated"),
            )
            r.safe_source(store / "demo_sprite.jpg", g)
            for path in (
                store / "photo.jpg",
                base / "abc_sprite.jpg",
                store / "generated" / "x_sprite.jpg",
                store / ".." / "x_sprite.jpg",
            ):
                with self.assertRaises(r.Refused):
                    r.safe_source(path, g)

    def test_no_traversal(self):
        with self.assertRaises(r.Refused):
            r.restore({}, dict(key="../other"))

    def test_confirmation(self):
        with patch.object(r, "proof", return_value=({}, [])):
            for french, wrong in [(False, "SUPPRIMER 5"), (True, "DELETE 5")]:
                with self.assertRaises(r.Refused):
                    r.remove(
                        None,
                        5,
                        {},
                        dict(allow_delete=True, french=french),
                        dict(action="delete", stamp=r.sha("{}"), confirm=wrong),
                    )
