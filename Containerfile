# See https://docs.astral.sh/uv/guides/integration/docker/#available-images
# The image's Debian python3 is ignored (UV_PYTHON_PREFERENCE): uv installs
# the Python pyproject.toml asks for.
FROM --platform=linux/amd64 ghcr.io/astral-sh/uv:debian as backend
WORKDIR /src
ENV PYTHONUNBUFFERED=1 \
    UV_PYTHON_INSTALL_DIR=/opt/uv \
    UV_PYTHON_CACHE_DIR=/root/.cache/uv/python \
    UV_PYTHON_PREFERENCE=only-managed \
    UV_NO_DEV=1 \
    UV_FROZEN=1
ADD pyproject.toml uv.lock .
RUN --mount=type=cache,id=uv-cache,target=/root/.cache/uv uv sync
ADD . /src
COPY conf/_env .env
# Ensure all files are readable by the deploy user while keeping root
# ownership. Only touch files which need it: a chmod copies the file into
# the layer even when the mode doesn't change, and .venv is readable already.
RUN find /src -path /src/.venv -prune -o \( ! -perm -a+r -o -type d ! -perm -a+x \) -exec chmod a+rX {} +
RUN uv run python manage.py collectstatic --noinput && rm .env
RUN useradd -U -m deploy
USER deploy
EXPOSE 8000
CMD ["uv", "run", "granian", "--interface", "wsgi", "wsgi:application", "--workers", "2", "--host", "0.0.0.0", "--port", "8000", "--respawn-failed-workers", "--static-path-mount", "/src/static/", "--static-path-expires", "720d"]
