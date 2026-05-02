FROM python:3.12-slim

WORKDIR /app

# System-Deps: lxml braucht libxml2/libxslt + build essentials, nur fuer Wheel-Install
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        libxml2-dev \
        libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY src/ ./src/
COPY configs/ ./configs/

# Editable-Install — bei Volume-Mount in dev kommt Live-Code rein
RUN pip install --no-cache-dir -e .

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')" || exit 1

CMD ["uvicorn", "ws_bridge.main:app", "--host", "0.0.0.0", "--port", "8000"]
