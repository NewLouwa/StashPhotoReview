import datetime, hashlib, json, os, re, sqlite3, sys, tempfile, urllib.request
from collections import defaultdict
from pathlib import Path

from contextlib import contextmanager


@contextmanager
def locked(state):
    state.mkdir(mode=0o700, exist_ok=True)
    require(state.resolve() == state)
    with sqlite3.connect(str(state / "operations.sqlite"), timeout=1) as lock:
        lock.execute("BEGIN IMMEDIATE")
        yield


GEN = [
    "previews",
    "imagePreviews",
    "sprites",
    "phashes",
    "imageThumbnails",
    "imagePhashes",
    "clipPreviews",
]
SCAN = [
    "Previews",
    "ImagePreviews",
    "Sprites",
    "Phashes",
    "Thumbnails",
    "ImagePhashes",
    "ClipPreviews",
]

FRENCH = False


def tr(en, fr):
    return fr if FRENCH else en


class Refused(Exception):
    pass


def require(test, msg=None):
    if msg is None:
        msg = tr(
            "Safety check failed. Refresh the review.",
            "Contrôle de sécurité refusé. Actualisez le diagnostic.",
        )
    if not test:
        raise Refused(msg)


def api(query, **variables):
    cookie = SC.get("SessionCookie") or {}
    headers = {"Content-Type": "application/json"}
    if cookie.get("Name"):
        headers["Cookie"] = cookie["Name"] + "=" + cookie["Value"]
    req = urllib.request.Request(
        SC.get("Scheme", "http") + "://127.0.0.1:" + str(int(SC["Port"])) + "/graphql",
        json.dumps(dict(query=query, variables=variables)).encode(),
        headers,
    )
    with urllib.request.urlopen(req, timeout=40) as response:
        obj = json.load(response)
    require(
        not obj.get("errors"),
        tr(
            "Stash did not confirm the operation. Refresh before retrying.",
            "Opération Stash non confirmée. Actualisez avant de réessayer.",
        ),
    )
    return obj["data"]


def config():
    global FRENCH
    c = api(
        "{configuration{general{stashes{path} pluginsPath configFilePath databasePath generatedPath metadataPath cachePath blobsPath backupDirectoryPath deleteTrashPath customPerformerImageLocation} plugins ui}}"
    )["configuration"]
    g = c["general"]
    require(Path(g["databasePath"]).is_absolute())
    prefs = (c["plugins"] or {}).get("photo_review") or {}
    tasks = (c["ui"] or {}).get("taskDefaults", {})
    flags = [
        [
            tasks.get("generate", {}).get(k),
            tasks.get("scan", {}).get("scanGenerate" + v),
        ]
        for k, v in zip(GEN, SCAN)
    ]
    FRENCH = prefs.get("french") is True
    return g, prefs, flags


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def group_key(n):
    stem = Path(n).stem.casefold()
    if re.search(r"(_sprite$|\.(mp4|mkv|avi|mov|webm|wmv|m4v)$)", stem):
        return ""
    date = re.search(r"(?<!\d)((?:19|20)\d\d)[_-]?(\d\d)[_-]?(\d\d)(?!\d)", stem)
    if date:
        try:
            return datetime.date(*map(int, date.groups())).isoformat()
        except ValueError:
            return ""
    m = re.fullmatch(r"(.+?)[_ -]+(\d{1,6})", stem)
    return m[1] if m and re.search(r"[^\W\d_]{2}", m[1]) else ""


def groups(db):
    pools = defaultdict(lambda: defaultdict(set))
    sql = """select f.parent_folder_id,a.image_id,f.basename from images_files a
    join files f on f.id=a.file_id where f.zip_file_id is null
    and not exists(select 1 from images_files x where x.image_id=a.image_id and x.file_id!=a.file_id)
    and not exists(select 1 from galleries_images gi join galleries g on g.id=gi.gallery_id
    where gi.image_id=a.image_id and g.folder_id is null and coalesce(g.code,'') not like 'PHOTOREVIEW-%')"""
    for gid, i, n in db.execute(sql):
        key = group_key(n)
        if key and gid:
            pools[gid][i].add(key)
    out = []
    for gid, items in sorted(pools.items()):
        buckets = defaultdict(list)
        for i, keys in items.items():
            if len(keys) == 1 and "" not in keys:
                buckets[next(iter(keys))].append(i)
        for key, ids in sorted(buckets.items(), key=lambda x: (-len(x[1]), x[0])):
            if len(ids) < 5:
                continue
            ids.sort()
            code = "PHOTOREVIEW-" + sha(str(gid) + "/" + key)[:20]
            existing = db.execute(
                "select id,title from galleries where code=?", (code,)
            ).fetchone()
            out.append(
                dict(
                    src=gid,
                    label=key,
                    token=sha(code + str(ids)),
                    code=code,
                    ids=ids,
                    existing=list(existing) if existing else None,
                )
            )
    return out


def create(db, a):
    item = next((x for x in groups(db) if x["token"] == a.get("token")), None)
    require(item and a.get("count") == len(item["ids"]))
    title = str(a.get("title", "")).strip()
    require(
        0 < len(title) <= 200,
        tr(
            "Enter a title of up to 200 characters.",
            "Titre requis, 200 caractères maximum.",
        ),
    )
    if item["existing"]:
        gid = item["existing"][0]
        require(
            a.get("resume") == gid
            and not db.execute(
                "select folder_id from galleries where id=?", (gid,)
            ).fetchone()[0]
        )
        current = {
            r[0]
            for r in db.execute(
                "select image_id from galleries_images where gallery_id=?", (gid,)
            )
        }
        require(
            current < set(item["ids"]),
            tr(
                "This gallery already exists or has changed.",
                "Cette galerie existe déjà ou a été modifiée.",
            ),
        )
    else:
        require(
            not db.execute(
                "select 1 from galleries where title=? collate nocase", (title,)
            ).fetchone(),
            tr("This title already exists.", "Ce titre existe déjà."),
        )
        gid = int(
            api(
                "mutation($t:String!,$c:String!){galleryCreate(input:{title:$t,code:$c}){id}}",
                t=title,
                c=item["code"],
            )["galleryCreate"]["id"]
        )
        current = set()
    for pos in range(0, len(item["ids"]), 400):
        ids = [str(i) for i in item["ids"][pos : pos + 400] if i not in current]
        if ids:
            api(
                "mutation($g:ID!,$i:[ID!]!){addGalleryImages(input:{gallery_id:$g,image_ids:$i})}",
                g=str(gid),
                i=ids,
            )
    require(
        {
            r[0]
            for r in db.execute(
                "select image_id from galleries_images where gallery_id=?", (gid,)
            )
        }
        == set(item["ids"]),
        tr(
            "Incomplete gallery. Refresh and resume the group.",
            "Galerie incomplète. Actualisez et reprenez le groupe.",
        ),
    )
    return dict(message=tr("Gallery confirmed", "Galerie validée"), gallery=gid)


def snapshot(db, i):
    data = {}
    for table in (
        "images",
        "images_files",
        "images_tags",
        "performers_images",
        "image_urls",
        "image_custom_fields",
        "galleries_images",
    ):
        col = "id" if table == "images" else "image_id"
        data[table] = [
            dict(r)
            for r in db.execute("select * from " + table + " where " + col + "=?", (i,))
        ]
    data["files"] = [
        dict(r)
        for r in db.execute(
            """select f.*,d.path,h.fingerprint from files f join folders d on d.id=f.parent_folder_id
        join images_files a on a.file_id=f.id join files_fingerprints h on h.file_id=f.id and h.type='md5' where a.image_id=?""",
            (i,),
        )
    ]
    return data


def roots(g):
    return [Path(x["path"]).resolve(strict=True) for x in g["stashes"] if x.get("path")]


def state_dir(g):
    folder = (
        Path(g["configFilePath"]).resolve(strict=True).parent / "photo-review-state"
    )
    require(
        folder.resolve() == folder
        and not any(folder.is_relative_to(r) for r in roots(g))
    )
    return folder


def safe_source(p, g):
    require(
        p.is_absolute() and p.resolve() == p and p.name.lower().endswith("_sprite.jpg")
    )
    require(any(p.is_relative_to(r) for r in roots(g)))
    for k, v in g.items():
        if k.endswith("Path") and v:
            require(Path(v).is_absolute() and not p.is_relative_to(Path(v).resolve()))
    require(not p.is_relative_to(state_dir(g)))


def catalog(db):
    out = []
    for (
        i,
    ) in db.execute("""select distinct a.image_id from images_files a join files f on f.id=a.file_id
        where lower(substr(f.basename,-11))='_sprite.jpg' order by a.image_id"""):
        d = snapshot(db, i)
        out.append(
            dict(
                id=i,
                n=len(d["images_files"]),
                ok=eligible(db, d),
                tags=len(d["images_tags"]),
                people=len(d["performers_images"]),
                galleries=[x["gallery_id"] for x in d["galleries_images"]],
            )
        )
    return out


def eligible(db, d):
    return (
        len(d["files"]) == len(d["images_files"]) == 1
        and d["files"][0]["zip_file_id"] is None
        and not any(
            x["cover"]
            or db.execute(
                "select folder_id from galleries where id=?", (x["gallery_id"],)
            ).fetchone()[0]
            != d["files"][0]["parent_folder_id"]
            for x in d["galleries_images"]
        )
    )


def regular(p):
    require(
        p.is_absolute()
        and p.resolve(strict=True) == p
        and p.is_file()
        and p.stat().st_nlink == 1
        and 0 < p.stat().st_size <= 16000000
    )
    return p.read_bytes()


def proof(db, i, g):
    d = snapshot(db, i)
    require(eligible(db, d) and d["images"])
    files = []
    for f in d["files"]:
        p = Path(f["path"]) / f["basename"]
        safe_source(p, g)
        require(p.name == f["basename"] and p.parent == Path(f["path"]))
        require(
            db.execute(
                "select count(*) from images_files where file_id=?", (f["id"],)
            ).fetchone()[0]
            == 1
        )
        for t in ["scenes_files", "galleries_files"]:
            require(
                not db.execute(
                    "select 1 from " + t + " where file_id=?", (f["id"],)
                ).fetchone()
            )
        data = regular(p)
        require(hashlib.md5(data).hexdigest() == f["fingerprint"])
        m = [
            h
            for n, h in db.execute("""select f.basename,h.fingerprint from scenes_files s
        join files f on f.id=s.file_id join files_fingerprints h on h.file_id=f.id and h.type='oshash'""")
            if Path(n).stem.lower() == p.name[:-11].lower()
        ]
        require(
            len(m) == 1 and re.fullmatch("[a-fA-F0-9]{16}", m[0]),
            tr(
                "Missing video or ambiguous match.",
                "Vidéo absente ou correspondance ambiguë.",
            ),
        )
        base = str(Path(g["generatedPath"]) / "vtt" / m[0])
        require(
            regular(Path(base + "_sprite.jpg")) == data
            and b"xywh" in regular(Path(base + "_thumbs.vtt"))[:512],
            tr("Sprite or VTT mismatch.", "Sprite ou VTT différent."),
        )
        files.append(data)
    return d, files


def serialize(d):
    return json.dumps(d, sort_keys=True, default=lambda v: dict(hex=v.hex()))


def remove(db, i, g, prefs, a):
    d, files = proof(db, i, g)
    stamp = sha(serialize(d))
    if a["action"] == "check":
        return dict(
            stamp=stamp,
            bytes=sum(map(len, files)),
            n=len(files),
            links=sum(
                len(d[t])
                for t in [
                    "performers_images",
                    "images_tags",
                    "image_urls",
                    "image_custom_fields",
                ]
            ),
        )
    require(
        prefs.get("allow_delete") is True
        and a.get("confirm")
        == ("SUPPRIMER " if prefs.get("french") is True else "DELETE ") + str(i)
        and stamp == a.get("stamp")
    )
    require(
        not api("{jobQueue{status}}")["jobQueue"],
        tr(
            "Wait for the Stash queue to empty before deleting.",
            "Attendez la fin des tâches Stash avant suppression.",
        ),
    )
    dest = Path(tempfile.mkdtemp(prefix=str(i) + "-", dir=state_dir(g)))
    for j, data in enumerate(files):
        target = dest / (str(j) + ".jpg")
        target.write_bytes(data)
        require(target.read_bytes() == data)
    (dest / "record.json").write_text(serialize(d), encoding="utf8")
    require((dest / "record.json").read_text(encoding="utf8") == serialize(d))
    g2, p2, _ = config()
    require(
        p2.get("allow_delete") is True
        and p2.get("allow_changes") is True
        and g == g2
        and proof(db, i, g2) == (d, files)
    )
    require(
        api(
            "mutation($i:ID!){imageDestroy(input:{id:$i,delete_file:true,delete_generated:false})}",
            i=str(i),
        )["imageDestroy"]
    )
    require(
        not snapshot(db, i)["images"]
        and all(not (Path(f["path"]) / f["basename"]).exists() for f in d["files"]),
        tr(
            "Partial deletion. Check the backup.",
            "Suppression partielle. Vérifiez la sauvegarde.",
        ),
    )
    (dest / "removed").touch()
    return dict(
        message=tr(
            "Copy removed. Private backup in ", "Copie retirée. Sauvegarde privée dans "
        )
        + str(dest)
    )


def history(g):
    root = Path(g["configFilePath"]).resolve().parent / "photo-review-state"
    if not root.is_dir() or root.is_symlink():
        return []
    return [
        dict(key=x.name, restored=(x / "restored").exists())
        for x in sorted(root.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True)
        if re.fullmatch(r"\d+-[\w-]+", x.name) and (x / "removed").is_file()
    ]


def restore(g, a):
    key = a["key"]
    require(re.fullmatch(r"\d+-[\w-]+", key))
    folder = state_dir(g) / key
    require(
        folder.resolve() == folder
        and (folder / "removed").is_file()
        and not (folder / "restored").exists()
    )
    f = json.loads(regular(folder / "record.json"))["files"][0]
    data = regular(folder / "0.jpg")
    require(hashlib.md5(data).hexdigest() == f["fingerprint"])
    target = Path(f["path"]) / f["basename"]
    safe_source(target, g)
    require(
        not target.exists()
        and target.name == f["basename"]
        and target.parent == Path(f["path"])
    )
    with target.open("xb") as fp:
        fp.write(data)
    require(regular(target) == data)
    (folder / "restored").touch()
    return dict(
        message=tr(
            "File restored. Scan the folder to reindex it. Restore metadata manually.",
            "Fichier restauré. Scannez le dossier et restaurez les métadonnées manuellement.",
        )
    )


def run(db, a, g, p, flags):
    action = a["action"]
    if action == "list":
        items = groups(db)
        for it in items:
            ids = it.pop("ids")
            it.update(count=len(ids), sample=[ids[0], ids[len(ids) // 2], ids[-1]])
            if it["existing"]:
                it["complete"] = set(ids) == {
                    r[0]
                    for r in db.execute(
                        "select image_id from galleries_images where gallery_id=?",
                        (it["existing"][0],),
                    )
                }
        return dict(
            history=history(g),
            safe=p.get("allow_changes") is not True,
            french=FRENCH,
            groups=items,
            sprites=catalog(db),
            flags=flags,
            allow=p.get("allow_delete") is True and p.get("allow_changes") is True,
            preview=p.get("no_preview") is not True,
            prefix=p.get("prefix") or "Collection",
        )
    if action == "members":
        for item in groups(db):
            if item["token"] == a.get("token"):
                return dict(ids=item["ids"])
        raise Refused(tr("Group changed. Refresh.", "Groupe modifié. Actualisez."))
    if action == "check":
        return remove(db, int(a["id"]), g, p, a)
    require(
        action in ("create", "delete", "restore") and p.get("allow_changes") is True
    )
    os.umask(0o077)
    with locked(state_dir(g)):
        if action == "restore":
            return restore(g, a)
        if action == "create":
            return create(db, a)
        return remove(db, int(a["id"]), g, p, a)


if __name__ == "__main__":
    try:
        payload = json.load(sys.stdin)
        SC = payload["server_connection"]
        cfg = config()
        db = sqlite3.connect(
            Path(cfg[0]["databasePath"]).as_uri() + "?mode=ro", uri=True
        )
        db.row_factory = sqlite3.Row
        db.execute("pragma query_only=ON")
        print(json.dumps({"output": run(db, payload["args"], *cfg)}))
    except Exception as exc:
        print(
            json.dumps(
                {
                    "output": {
                        "problem": str(exc)
                        if isinstance(exc, Refused)
                        else tr(
                            "Operation interrupted ({}). Refresh and check before retrying.",
                            "Opération interrompue ({}). Actualisez et contrôlez avant de réessayer.",
                        ).format(type(exc).__name__)
                    }
                }
            )
        )
