FROM python:3.11-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir fastapi uvicorn sqlalchemy aiosqlite asyncpg greenlet pydantic httpx
COPY humangate ./humangate
RUN useradd -m -u 10001 praxis && chown -R praxis:praxis /app
USER praxis
EXPOSE 8081
HEALTHCHECK --interval=15s --timeout=3s --retries=3 CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8081/health', timeout=2)" || exit 1
CMD ["uvicorn", "humangate.backend.main:app", "--host", "0.0.0.0", "--port", "8081"]
