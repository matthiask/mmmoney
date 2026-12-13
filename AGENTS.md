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
