(() => {
  "use strict";
  const api = window.PluginApi,
    R = api.React,
    h = R.createElement,
    { useState: S } = R;
  const { gql, useApolloClient } = api.libraries.Apollo;
  const path = "/photo-review",
    key = "photo-review.hide.v1";
  const rules = [
    ["s", ["Sprites", "Sprites"], "_sprite[.]jpg$"],
    [
      "w",
      ["WebP contact sheets", "Planches WebP"],
      "[.](mp4|mov|m4v|mkv|avi|wmv|webm|flv|mpg|mpeg|ts)[.]webp$",
    ],
    [
      "j",
      ["Static contact sheets", "Planches fixes"],
      "[.](mp4|mov|m4v|mkv|avi|wmv|webm|flv|mpg|mpeg|ts)([.]|_thumbs[0-9a-f]*[.])(jpe?g|png)$",
    ],
    [
      "c",
      ["Contact sheets in Screens folders", "Planches des dossiers Screens"],
      "/screens/[^/]+[.](png|webp|jpe?g)$",
    ],
    [
      "p",
      ["Cover filenames", "Couvertures nommées"],
      "/(cover|folder|poster|fanart|backdrop|banner|front|back)[.](jpe?g|png|webp)$",
    ],
    [
      "m",
      ["Artwork in Movies", "Illustrations du dossier Movies"],
      "/movies/[^/]+[.](jpe?g|png|webp)$",
    ],
  ];
  const pref = (id) => (id === "s" ? key : "photo-review.hide." + id);
  const hidden = (id) => {
    const v = localStorage.getItem(pref(id));
    return v === "1";
  };
  const pattern = (list) =>
    "(?i)(" +
    list.map((x) => x[2].replaceAll("/", String.raw`[/\\]`)).join("|") +
    ")";
  function mask(f) {
    const make = f.makeFilter.bind(f);
    const enabled = rules.filter(([id]) => hidden(id));
    f.makeFilter = () => {
      const q = make();
      return {
        ...q,
        AND: {
          path: { modifier: "NOT_MATCHES_REGEX", value: pattern(enabled) },
          ...(q.AND ? { AND: q.AND } : {}),
        },
      };
    };
    return f;
  }
  api.patch.before("FilteredImageList", (p) => {
    if (p.view !== "images" || !rules.some(([id]) => hidden(id))) return [p];
    return [
      { ...p, filterHook: p.filterHook ? (f) => mask(p.filterHook(f)) : mask },
    ];
  });
  const lookup = gql`
    query TriPhotoCandidates($p: String!, $page: Int!) {
      findImages(
        image_filter: { path: { modifier: MATCHES_REGEX, value: $p } }
        filter: { page: $page, per_page: 24, sort: "id", direction: ASC }
      ) {
        count
        images {
          id
        }
      }
    }
  `;
  const op = gql`
    mutation TriPhoto($a: Map!) {
      runPluginOperation(plugin_id: "photo_review", args: $a)
    }
  `;
  const link = (url, title) =>
    h("a", { href: url, target: "_blank", rel: "noopener noreferrer" }, title);

  const names = [
    ["Video previews", "Aperçus vidéo"],
    ["Animated image previews", "Aperçus d’images animées"],
    ["Scrubber sprites", "Sprites de progression"],
    ["Video fingerprints", "Empreintes vidéo"],
    ["Image thumbnails", "Vignettes des images"],
    ["Image fingerprints", "Empreintes des images"],
    ["Image sequence previews", "Aperçus des séquences d’images"],
  ];
  function Page() {
    const client = useApolloClient(),
      [d, set] = S(null),
      [busy, wait] = S(false),
      [err, error] = S(""),
      [msg, note] = S(null),
      [tab, show] = S(0),
      [, toggle] = S(0),
      [pics, preview] = S(false),
      [kind, filter] = S("all"),
      [sel, select] = S(null),
      [answer, type] = S(""),
      [pg, page] = S(0);
    const t = (en, fr) => (d?.french ? fr : en);
    const num = (n) => n.toLocaleString(t("en-US", "fr-FR"));
    async function send(a) {
      const res = await client.mutate({
        mutation: op,
        variables: { a },
        fetchPolicy: "no-cache",
      });
      const x = res.data.runPluginOperation;
      if (x.problem) throw Error(x.problem);
      return x;
    }
    async function run(a = { action: "list" }, cb) {
      wait(true);
      error("");
      note(null);
      try {
        const x = await send(a);
        if (cb) cb(x);
        else {
          select(null);
          type("");
          page(0);
          if (x.message) note(x);
          set(a.action === "list" ? x : await send({ action: "list" }));
        }
      } catch (e) {
        error(e.message);
        select(null);
      } finally {
        wait(false);
      }
    }
    R.useEffect(() => {
      run();
    }, []);
    const btn = (t, fn, c = "", disabled = false) =>
      h(
        "button",
        {
          type: "button",
          className: c,
          onClick: fn,
          disabled: busy || disabled,
        },
        t,
      );
    const text = (t) => h("p", null, t);
    const thumb = (id) =>
      h(
        "a",
        { key: id, target: "_blank", rel: "noopener", href: "/images/" + id },
        pics && d.preview
          ? h("img", {
              loading: "lazy",
              src: "/image/" + id + "/thumbnail",
              alt: "#" + id,
            })
          : "#" + id,
      );
    const grid = (ids) =>
      h("div", { className: "tr-thumbs" }, ...ids.map(thumb));
    const pager = (n) =>
      h(
        "div",
        { className: "tr-row" },
        btn("‹", () => page(pg - 1), "", pg === 0),
        num(pg + 1) + " / " + Math.max(1, Math.ceil(n / 24)),
        btn("›", () => page(pg + 1), "", (pg + 1) * 24 >= n),
      );
    const [results, updateResults] = S(null);
    async function inspect(rule, n = 1) {
      wait(true);
      error("");
      note(null);
      try {
        const res = await client.query({
          query: lookup,
          variables: { p: pattern([rule]), page: n },
          fetchPolicy: "no-cache",
        });
        updateResults({ rule, n, ...res.data.findImages });
      } catch (e) {
        error(e.message);
      } finally {
        wait(false);
      }
    }
    function exclusions() {
      return h(
        "section",
        null,
        h("h4", null, t("Hide in Images", "Masquer dans Photos")),
        text(
          t(
            "These rules also apply to future imports in this browser. They leave files, galleries and playback untouched.",
            "Choix enregistrés sur ce navigateur. Les règles s’appliquent aussi aux futurs imports. Aucune suppression et aucun changement dans le lecteur ou les galeries.",
          ),
        ),
        link("/images", t("Open Images ↗", "Ouvrir Photos ↗")),
        ...rules.map((rule) => {
          const [id, title] = rule;
          return h(
            "article",
            { key: id },
            h(
              "div",
              { className: "tr-grow" },
              h("strong", null, t(...title)),
              text(
                {
                  s: t("Files ending in _sprite.jpg", "Fichiers _sprite.jpg"),
                  w: t(
                    "For example .mp4.webp • may be animated",
                    "Ex. .mp4.webp • parfois animées",
                  ),
                  j: t(
                    "Examples include .mp4.jpg, .mov.jpg and associated thumbnails",
                    "Ex. .mp4.jpg, .mov.jpg et miniatures associées",
                  ),
                  c: t(
                    "Images directly inside a Screens folder",
                    "Images directement dans un dossier Screens",
                  ),
                  p: t(
                    "Exact names cover, folder, poster, fanart, backdrop, banner, front or back",
                    "Noms exacts cover, folder, poster, fanart, backdrop, banner, front ou back",
                  ),
                  m: t(
                    "Broad rule • all JPG, PNG or WebP images directly under Movies, including photos",
                    "Option large • toutes les images JPG, PNG ou WebP directement sous Movies, y compris les photos éventuelles",
                  ),
                }[id],
              ),
            ),
            btn(t("Review", "Examiner"), () => inspect(rule)),
            btn(
              hidden(id)
                ? t("Hidden · show", "Masqué · afficher")
                : t("Visible · hide", "Visible · masquer"),
              () => {
                localStorage.setItem(pref(id), hidden(id) ? "0" : "1");
                toggle((x) => x + 1);
              },
              hidden(id) ? "tr-on" : "",
            ),
          );
        }),
        results &&
          h(
            "section",
            null,
            h("h5", null, t(...results.rule[1]) + " · " + num(results.count)),
            grid(results.images.map((x) => x.id)),
            h(
              "div",
              { className: "tr-row" },
              btn(
                "‹",
                () => inspect(results.rule, results.n - 1),
                "",
                results.n <= 1,
              ),
              results.n + " / " + Math.max(1, Math.ceil(results.count / 24)),
              btn(
                "›",
                () => inspect(results.rule, results.n + 1),
                "",
                results.n * 24 >= results.count,
              ),
              btn(t("Close", "Fermer"), () => updateResults(null)),
            ),
          ),
      );
    }
    function sprites() {
      const list = d.sprites.filter(
        (x) => kind === "all" || x.ok === (kind === "ok"),
      );
      return h(
        "section",
        null,
        text(
          t(
            "Manage visibility under Exclusions. Only verified sprite copies are eligible for deletion.",
            "Le masquage se règle dans l’onglet Exclusions. Seuls les sprites vérifiés peuvent être supprimés.",
          ),
        ),
        !d.allow &&
          text(
            t(
              "Deletion is locked. To enable it, open Settings → Plugins → Photo Review / Tri photo.",
              "Suppression verrouillée. Pour l’autoriser, ouvrez Paramètres → Plugins → Tri photo.",
            ),
          ),
        h(
          "div",
          { className: "tr-row" },
          ...[
            ["all", t("All", "Tous")],
            ["ok", t("Candidates", "Candidats")],
            ["other", t("Keep", "À conserver")],
          ].map(([k, label]) =>
            btn(
              label,
              () => {
                filter(k);
                page(0);
              },
              kind === k ? "tr-on" : "",
            ),
          ),
          list.length + t(" records", " fiches"),
        ),
        pager(list.length),
        ...list.slice(pg * 24, pg * 24 + 24).map((x) =>
          h(
            "article",
            { key: x.id },
            thumb(x.id),
            h(
              "div",
              { className: "tr-grow" },
              h(
                "strong",
                null,
                x.ok
                  ? t("Recheck this copy", "Copie à revérifier")
                  : t(
                      "Protected • identity unverified",
                      "Protégée • identité non prouvée",
                    ),
              ),
              text(
                x.n +
                  t(" file(s) · ", " fichier(s) · ") +
                  x.tags +
                  " tags · " +
                  x.people +
                  t(" performers · Gallery ", " artistes · Galerie ") +
                  x.galleries.join(", "),
              ),
            ),
            x.ok &&
              btn(t("Verify", "Vérifier"), () =>
                run({ action: "check", id: x.id }, (v) => {
                  select({ ...v, id: x.id });
                  type("");
                  page(0);
                }),
              ),
          ),
        ),
        pager(list.length),
      );
    }
    function galleries() {
      return h(
        "section",
        null,
        text(
          t(
            "Grouped by folder and filename date or numbered prefix. Review each series first.",
            "Groupes par dossier et par date ou préfixe numéroté. Vérifiez chaque série.",
          ),
        ),
        ...d.groups.map((g, j) =>
          h(
            "article",
            { key: g.token },
            h(
              "div",
              { className: "tr-grow" },
              h(
                "small",
                null,
                t("Folder ", "Dossier ") +
                  g.src +
                  "  /  " +
                  (!/^\d{4}-\d{2}-\d{2}$/.test(g.label)
                    ? "S" + String(j + 1).padStart(2, "0")
                    : t("Day", "Jour")),
              ),
              h("h5", null, g.label),
              num(g.count) + t(" records ", " fiches "),
              g.existing &&
                link(
                  "/galleries/" + g.existing[0],
                  g.complete
                    ? t("Created ↗", "Créée ↗")
                    : t("Review needed ↗", "À vérifier ↗"),
                ),
            ),
            grid(g.sample),
            btn(t("Review", "Examiner"), () =>
              run({ action: "members", token: g.token }, (x) => {
                select({ ...g, ...x });
                type(g.existing?.[1] || d.prefix + " · " + g.label);
                page(0);
              }),
            ),
          ),
        ),
      );
    }
    function detail() {
      const back = btn(t("← Back", "← Retour"), () => {
        select(null);
        page(0);
        type("");
      });
      if (sel.ids)
        return h(
          "section",
          null,
          back,
          h("h3", null, sel.label),
          text(
            num(sel.count) +
              t(" records • source folder ", " fiches • dossier source ") +
              sel.src +
              t(
                " stays intact. No files will move.",
                " conservée. Aucun déplacement de fichier.",
              ),
          ),
          h(
            "div",
            { className: "tr-row" },
            h("input", {
              value: answer,
              maxLength: 200,
              disabled: !!sel.existing,
              placeholder: t("Gallery title", "Titre de la galerie"),
              onChange: (e) => type(e.target.value),
            }),
            sel.complete
              ? link(
                  "/galleries/" + sel.existing[0],
                  t("View gallery", "Voir la galerie"),
                )
              : btn(
                  sel.existing
                    ? t("Complete gallery", "Compléter la galerie")
                    : t("Confirm and create", "Valider et créer"),
                  () => {
                    if (
                      confirm(
                        t("Add ", "Associer ") +
                          sel.count +
                          t(" records to “", " fiches à « ") +
                          answer +
                          t("”?", " » ?"),
                      )
                    )
                      run({
                        action: "create",
                        count: sel.count,
                        title: answer,
                        token: sel.token,
                        resume: sel.existing?.[0],
                      });
                  },
                  "tr-main",
                  d.safe || !answer.trim(),
                ),
          ),
          pager(sel.count),
          grid(sel.ids.slice(pg * 24, pg * 24 + 24)),
          pager(sel.count),
        );
      return h(
        "section",
        null,
        back,
        h(
          "h3",
          null,
          t("Delete record #", "Suppression de la fiche #") + sel.id,
        ),
        grid([sel.id]),
        text(
          sel.n +
            t(
              " file(s) in the library · ",
              " fichier(s) dans la bibliothèque · ",
            ) +
            num(sel.bytes) +
            t(" bytes · ", " octets · ") +
            sel.links +
            t(
              " metadata links. The copy matches the player sprite and the VTT has been checked.",
              " liens de métadonnées. Copie identique au sprite du lecteur et VTT vérifié.",
            ),
        ),
        text(
          t(
            "This deletes the record, its links and all its copies in the library. Generated files stay in place. A private backup is saved first in photo-review-state. Restore metadata manually. The job queue must be empty.",
            "La fiche, ses associations et toutes ses copies dans la bibliothèque seront supprimées. Les fichiers générés restent en place. Sauvegarde privée préalable dans photo-review-state. Restauration manuelle des métadonnées. File de tâches vide requise.",
          ),
        ),
        d.allow
          ? h(
              "div",
              { className: "tr-row" },
              h("input", {
                placeholder: t("DELETE ", "SUPPRIMER ") + sel.id,
                value: answer,
                onChange: (e) => type(e.target.value),
              }),
              btn(
                t("Delete", "Supprimer"),
                () =>
                  run({
                    action: "delete",
                    id: sel.id,
                    stamp: sel.stamp,
                    confirm: answer,
                  }),
                "tr-danger",
                answer !== t("DELETE ", "SUPPRIMER ") + sel.id,
              ),
            )
          : text(
              t(
                "Deletion is disabled in Settings → Plugins → Photo Review / Tri photo.",
                "Suppression désactivée dans Paramètres → Plugins → Tri photo.",
              ),
            ),
      );
    }
    function backups() {
      return h(
        "section",
        null,
        text(
          t(
            "Restore the file, then scan its folder. Metadata must be restored manually. Backups stay on disk.",
            "Restaurez le fichier puis scannez son dossier. Les métadonnées se restaurent manuellement. Les sauvegardes restent sur disque.",
          ),
        ),
        ...(d.history || []).map((x) =>
          h(
            "article",
            { key: x.key },
            x.key,
            x.restored
              ? t("Restored", "Restauré")
              : btn(
                  t("Restore file", "Restaurer"),
                  () => {
                    if (
                      confirm(t("Restore this file?", "Restaurer ce fichier ?"))
                    )
                      run({ action: "restore", key: x.key });
                  },
                  "",
                  d.safe,
                ),
          ),
        ),
      );
    }
    function settings() {
      const status = (b) =>
        b === true
          ? t("On", "Activé")
          : b === false
            ? t("Off", "Désactivé")
            : t("Unspecified", "Non précisé");
      return h(
        "section",
        null,
        h(
          "h4",
          null,
          t("Stash generation • read only", "Génération Stash • lecture seule"),
        ),
        text(
          t(
            "These are task defaults. The plugin does not run generation or change these settings.",
            "Valeurs par défaut des tâches. Le plugin ne lance aucune génération et ne modifie aucun de ces réglages.",
          ),
        ),
        ...names.map((n, i) =>
          h(
            "article",
            { key: n[0] },
            h("strong", { className: "tr-grow" }, t(...n)),
            t("Generation · ", "Génération · ") + status(d.flags[i][0]),
            "Scan · " + status(d.flags[i][1]),
          ),
        ),
        text(
          t("Copy deletion ", "Suppression des copies ") +
            (d.allow
              ? t("allowed after verification", "autorisée après vérification")
              : t("locked", "verrouillée")) +
            t(" · Prefix ", " · Préfixe ") +
            d.prefix +
            t(" · Thumbnails ", " · Miniatures ") +
            (d.preview
              ? t("on request", "sur demande")
              : t("disabled", "interdites")),
        ),
        link(
          "/settings?tab=plugins",
          t("Plugin settings ↗", "Paramètres des plugins ↗"),
        ),
        " · ",
        link("/settings?tab=tasks", t("Stash tasks ↗", "Tâches Stash ↗")),
      );
    }
    return h(
      "main",
      { id: "photo-review" },
      h(
        "header",
        null,
        h(
          "div",
          { className: "tr-grow" },
          h(
            "small",
            null,
            t("LIBRARY   /   2.0.0-beta.1", "BIBLIOTHÈQUE   /   2.0.0-beta.1"),
          ),
          h("h2", null, t("Photo Review", "Tri photo")),
        ),
        d?.preview &&
          btn(
            pics
              ? t("Hide thumbnails", "Cacher les miniatures")
              : t("Show thumbnails", "Voir les miniatures"),
            () => preview(!pics),
          ),
        btn(t("Refresh", "Actualiser"), () => run()),
      ),
      d &&
        h(
          "nav",
          null,
          ...[
            "Exclusions",
            "Sprites · " + d.sprites.length,
            t("Galleries · ", "Galeries · ") + d.groups.length,
            t("Safeguards", "Protections"),
            t("Backups", "Sauvegardes"),
          ].map((t, i) =>
            btn(
              t,
              () => {
                show(i);
                page(0);
                select(null);
                type("");
              },
              tab === i ? "tr-on" : "",
            ),
          ),
        ),
      busy && text(t("Checking…", "Contrôle en cours…")),
      err && h("aside", { role: "alert" }, err),
      msg &&
        h(
          "aside",
          null,
          msg.message,
          " ",
          msg.gallery &&
            link("/galleries/" + msg.gallery, t("Open ↗", "Ouvrir ↗")),
        ),
      d?.safe &&
        text(
          t(
            "Read-only mode. Enable library changes in plugin settings to create galleries or restore files.",
            "Mode lecture seule. Autorisez les modifications dans les paramètres du plugin pour créer des galeries ou restaurer des fichiers.",
          ),
        ),
      d &&
        (sel
          ? detail()
          : [exclusions, sprites, galleries, settings, backups][tab]()),
    );
  }
  api.register.route(path, Page);
})();
