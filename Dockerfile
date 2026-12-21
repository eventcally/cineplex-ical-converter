# Build the Vue frontend; Node is not part of the runtime image.
FROM node:22.23.4-slim AS frontend
WORKDIR /src
COPY frontend/package.json frontend/package-lock.json frontend/.npmrc frontend/
RUN cd frontend && npm ci
COPY frontend/ frontend/
RUN cd frontend && npm run build

FROM python:3.12-slim

EXPOSE 5000

# Turns off buffering for easier container logging
ENV PYTHONUNBUFFERED=1

# uv, pinned; copied from its distroless image rather than installed via pip.
COPY --from=ghcr.io/astral-sh/uv:0.12.1 /uv /uvx /bin/

# Runtime dependencies only, into /opt/venv (outside /app, so a bind mount over /app
# does not hide it).
ENV UV_PROJECT_ENVIRONMENT=/opt/venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never
ENV PATH="/opt/venv/bin:$PATH"

WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev

COPY . /app
COPY --from=frontend /src/project/presentation/web/static/dist /app/project/presentation/web/static/dist

RUN chmod u+x ./entrypoint.sh
ENTRYPOINT ["./entrypoint.sh"]
