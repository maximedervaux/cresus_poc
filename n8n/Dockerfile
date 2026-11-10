# n8n + Python du POC dans une même image, pour que les nœuds Execute Command lancent les scripts.
# Base Debian : Prophet n'est pas installable simplement sur l'image officielle n8n (Alpine).
FROM node:24-bookworm-slim AS node

FROM python:3.13-slim-bookworm
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /usr/local/lib/node_modules /usr/local/lib/node_modules
# --force : n8n impose @napi-rs/canvas-linux-arm64-musl, refusé sinon sur Debian (glibc)
RUN ln -s ../lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && npm install -g --force n8n@2.46.5

COPY requirements.txt /tmp/requirements.txt
RUN python -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r /tmp/requirements.txt

# Pas /app : n8n charge le .env de son dossier de travail et le transmettrait aux scripts,
# qui garderaient alors l'URL lue au démarrage même après une modification du .env
WORKDIR /root
EXPOSE 5678
