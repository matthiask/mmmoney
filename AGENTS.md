# Agent notes

- Dependencies are managed with uv (`pyproject.toml`, `uv.lock`); `uv sync`
  installs them into `.venv/`. Run commands with `uv run manage.py …`.
- Django 6.1, Python 3.14. Settings come from the environment (`.env`, read
  by speckenv); `conf/_env` has the placeholders for building the image.
- Tests: `PYTHONWARNINGS=all uv run manage.py test` (backend only, in
  `mmmoney/tests.py`: access, multitenancy, personal lists, the stats).
  Other checks: `uv run manage.py check`,
  `uv run manage.py makemigrations --check --dry-run`, `prek run -a` (ruff,
  djade, biome, django check). CI (`.github/workflows/tests.yml`) runs them
  without `.env`.
- Container: `Containerfile` (uv, granian with `--interface wsgi` on
  `wsgi.py`, granian also serves `static/`). The files in `htdocs/`
  (favicons, `manifest.json`) are served by `mmmoney/urls.py`.
- Translations: `uv run manage.py makemessages -l de --no-obsolete`, fill
  in `conf/locale/de/LC_MESSAGES/django.po`, then
  `uv run manage.py compilemessages -l de --ignore .venv`.
- UI: server-rendered templates and one stylesheet
  (`mmmoney/static/mmmoney/mmmoney.css`), no build step. The project
  overrides towel's `towel/_form_item.html` and `towel/_form_errors.html`.
  Amounts go through the `money` filter (`1’234.50`). Keep the UI plain
  and functional, see https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb
  (no decorative badges, gradients, cards or marketing copy).
- Icons: `htdocs/icon.svg` is the source, `conf/icon/square.svg` and
  `conf/icon/maskable.svg` are its full-bleed variants (Apple touch icon,
  maskable manifest icon) with the same artwork. `conf/icon/build.sh`
  generates the PNGs and `favicon.ico` in `htdocs/` (ImageMagick).
  After changing the icon, raise the `?v=` in `base.html` and
  `manifest.json`: browsers (Firefox on Android especially) keep icons by
  URL and don't fetch them again.
- The site runs in the cluster. What's deployed is in the argocd repository
  (`~/projects/argocd`, `git pull` first): `mmmoney/values.yaml` has the
  deployed commit (`version:`) and the environment (`env:`). Deploy with
  `fl deploy mmmoney <path to this checkout>` from there. The `fabfile.py`
  here only has fh-fablib's general tasks.
- The site uses no cache (`CACHE_URL` is empty) and stores no media.
- Mails are sent as `no-reply@feinheit.ch`: the cluster's relay only accepts
  senders from `feinheit.ch`.
- Modernization checklist for all sites: `docs/modernisierung.md` in the
  argocd repository.
- Commit feature by feature, one logical change per commit, without
  Co-Authored-By or other AI attribution trailers.
