# Backend Dockerfile for NASA Space Biology Knowledge Engine
# Base: slim Python with build tools to handle native deps (e.g., hnswlib)
FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# System deps (kept minimal)
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for better layer caching
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend app code and vector DB
COPY backend/ ./
COPY chroma_db /app/chroma_db
COPY serviceAccountKey.json /app/serviceAccountKey.json
# Environment for runtime
ENV PORT=8080
ENV CHROMA_DB_PATH=/app/chroma_db
# If you include a key file in the image (for quick demos), set:
# ENV GOOGLE_APPLICATION_CREDENTIALS=/app/serviceAccountKey.json

EXPOSE 8080

# Start the API (respect Cloud Run's PORT env)
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}"]
