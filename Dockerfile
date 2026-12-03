FROM python:3.13-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

COPY pyproject.toml .
COPY src/ ./src/

RUN pip install --no-cache-dir .

ENTRYPOINT ["codeguard"]