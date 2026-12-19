#!/bin/bash
set -e
apt-get update -y
apt-get install -y docker.io docker-compose-v2 git
systemctl enable --now docker
git clone ${repo_url} /opt/app
cd /opt/app
docker compose up -d --build
