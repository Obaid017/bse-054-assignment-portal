FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY pytest.ini .
COPY templates/ ./templates/
COPY tests/ ./tests/

ENV DATA_DIR=/data
ENV PORT=5000

EXPOSE 5000

HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import json, os, sys, urllib.request; r = urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '5000') + '/health', timeout=2); sys.exit(0 if r.status == 200 and json.load(r).get('status') == 'ok' else 1)"

CMD ["python", "app.py"]