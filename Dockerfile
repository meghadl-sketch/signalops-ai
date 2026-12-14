FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 SIGNALOPS_STATE_DIR=/state
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -u 10001 -m signalops && mkdir /state && chown 10001:10001 /state
COPY --chown=10001:10001 . .
USER 10001
EXPOSE 8001
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8001/health',timeout=3)"
CMD ["python","-m","uvicorn","app:app","--host","0.0.0.0","--port","8001"]
