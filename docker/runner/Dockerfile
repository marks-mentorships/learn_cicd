FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir uv==0.13.6
ENV UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /warm
COPY pyproject.toml uv.lock ./
RUN uv sync --locked && rm -rf .venv
ENV UV_OFFLINE=1
