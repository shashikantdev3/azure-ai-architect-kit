# Fernhollow Assist API. Build context is the repository root (see azure.yaml),
# so the image can include the shared library (src/fernhollow) and the sample data.
FROM python:3.12.16-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src:/app/src/api \
    DATA_DIR=/app/data/docs

WORKDIR /app

COPY src/api/requirements.txt src/api/requirements.txt
RUN pip install --no-cache-dir --require-hashes --only-binary :all: -r src/api/requirements.txt

COPY src/fernhollow src/fernhollow
COPY src/api/app src/api/app
COPY data/docs data/docs

# Run as a non-root user.
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
