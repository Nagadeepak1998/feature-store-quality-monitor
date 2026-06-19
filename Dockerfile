FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN useradd --create-home --uid 10001 appuser

COPY pyproject.toml README.md ./
COPY src ./src
COPY samples ./samples

RUN pip install --no-cache-dir .

USER appuser
EXPOSE 8000

CMD ["uvicorn", "feature_store_quality_monitor.api:app", "--host", "0.0.0.0", "--port", "8000"]

