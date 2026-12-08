# Build from the archive root (the folder that holds gvr-toolkit/ and gvr-live/):
#   docker build -f gvr-live/Dockerfile -t gvr-live .
#   docker run -p 8080:8080 -e ANTHROPIC_API_KEY=sk-... gvr-live
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY gvr-toolkit /app/gvr-toolkit
RUN pip install --no-cache-dir "/app/gvr-toolkit[live]"
COPY gvr-live /app/gvr-live
RUN useradd --create-home --shell /usr/sbin/nologin gvr && chown -R gvr /app/gvr-live
USER gvr
WORKDIR /app/gvr-live
EXPOSE 8080
CMD ["uvicorn", "server:app", "--host", "0.0.0.0", "--port", "8080", "--proxy-headers"]
