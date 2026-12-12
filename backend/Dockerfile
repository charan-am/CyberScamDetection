# Build from the repository root:
#   docker build -f backend/Dockerfile -t cyberscamdetection-api .
#   docker run --rm -p 8000:8000 cyberscamdetection-api
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        tesseract-ocr \
        tesseract-ocr-eng \
        libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --shell /usr/sbin/nologin appuser

COPY requirements-api.txt pyproject.toml README.md ./
COPY src ./src
COPY content ./content
COPY models ./models

RUN pip install --no-cache-dir -r requirements-api.txt \
    && pip install --no-cache-dir --no-deps .

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/ready', timeout=3)"

# The platform's HTTPS reverse proxy terminates TLS. Do not run this container
# with a public plain-HTTP port.
CMD ["python", "-m", "uvicorn", "scamdetector.api:app", "--host", "0.0.0.0", "--port", "8000"]
