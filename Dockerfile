FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /uvx /bin/

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_LINK_MODE=copy \
    DJANGO_DEBUG=1 \
    DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1 \
    DJANGO_SECRET_KEY=dev-only-boardcontrol-troque-em-producao

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "uv run --no-sync manage.py migrate && uv run --no-sync manage.py preparar_dados && uv run --no-sync manage.py runserver 0.0.0.0:8000"]
