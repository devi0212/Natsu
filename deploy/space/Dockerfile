# Natsu API on Hugging Face Spaces (Docker, free CPU).
# Built from a folder that scripts/stage_space.py assembles: core/, api/, content/.
FROM python:3.11-slim

RUN useradd -m -u 1000 user
WORKDIR /app

COPY --chown=user core /app/core
RUN pip install --no-cache-dir /app/core "fastapi>=0.115" "uvicorn>=0.30"

COPY --chown=user api /app/api
COPY --chown=user content /app/content

ENV NATSU_CONTENT=/app/content \
    PYTHONUNBUFFERED=1
# NATSU_CORS (the web app's address) is set as a Space variable, not here.

USER user
WORKDIR /app/api
EXPOSE 7860
CMD ["uvicorn", "natsu_api.app:app", "--host", "0.0.0.0", "--port", "7860"]
