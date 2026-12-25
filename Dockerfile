FROM python:3.12-slim-bookworm

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY panel.py http_deneyi.py ./
COPY panel_ui/ ./panel_ui/

CMD ["sh", "-c", "exec python -m uvicorn panel:app --host 0.0.0.0 --port \"${PORT:-8080}\""]