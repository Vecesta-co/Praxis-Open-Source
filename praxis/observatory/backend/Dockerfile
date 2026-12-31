FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir fastapi uvicorn prometheus-client pydantic websockets
COPY observatory ./observatory
RUN useradd -m -u 10001 praxis && chown -R praxis:praxis /app
USER praxis
EXPOSE 8082
HEALTHCHECK --interval=15s --timeout=3s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8082/health', timeout=2)" || exit 1
CMD ["uvicorn", "observatory.backend.main:app", "--host", "0.0.0.0", "--port", "8082"]
