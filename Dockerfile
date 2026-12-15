FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY frontend/ .
RUN npm run build

FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp PORT=8080
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl ffmpeg libseccomp2 util-linux \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd -g 10001 aftplus && useradd -u 10001 -g aftplus --no-create-home --shell /usr/sbin/nologin aftplus
WORKDIR /app
RUN mkdir -p /app/data/config /app/data/downloads
COPY --from=frontend /usr/local/bin/node /usr/local/bin/node
COPY backend/requirements.txt .
RUN pip install --no-cache-dir --require-hashes -r requirements.txt
COPY backend/ ./backend/
COPY --from=frontend /build/dist ./frontend/dist
COPY LICENSE ./
COPY docker-entrypoint.sh /usr/local/bin/aftplus-entrypoint
RUN chmod 755 /usr/local/bin/aftplus-entrypoint
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/aftplus-entrypoint"]
