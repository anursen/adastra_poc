#!/bin/bash
set -euo pipefail

# ================================
# FastAPI + Nginx + HTTPS Deploy (Init / Update)
# ================================

PROJECT_NAME="adastra_agent"
PROJECT_ROOT="/root/projects/adastra"
PROJECT_DIR="$PROJECT_ROOT/adastra_agent"
VENV_DIR="$PROJECT_ROOT/venv"
DOMAIN="www.fatihsoftware.nl"
ROOT_DOMAIN="fatihsoftware.nl"
USER=$(whoami)

WEBROOT="/var/www/html"

MODE=${1:-""}

if [[ -z "$MODE" ]]; then
    echo "❌ Usage: $0 [init|update]"
    exit 1
fi

echo "🚀 Deploy starting... (mode: $MODE)"

# -------------------
if [[ "$MODE" == "init" ]]; then
    echo "📦 Updating system..."
    sudo apt update && sudo apt upgrade -y

    echo "📦 Installing required packages..."
    sudo apt install -y python3-pip python3-venv nginx certbot supervisor curl

    # Install uv
    echo "📦 Installing uv package installer..."
    curl -LsSf https://astral.sh/uv/install.sh | sh

    # Create virtual environment and install dependencies
    echo "🔧 Setting up Python environment..."
    python3 -m venv $VENV_DIR
    source $VENV_DIR/bin/activate
    pip install -r $PROJECT_DIR/requirements.txt
    pip install gunicorn

    echo "⚙️ Setting up Supervisor configuration..."
    SUPERVISOR_CONF="/etc/supervisor/conf.d/adastra.conf"

    sudo bash -c "cat > $SUPERVISOR_CONF" <<EOL
[program:adastra]
command=$VENV_DIR/bin/gunicorn server:app -w 4 -k uvicorn.workers.UvicornWorker -b 127.0.0.1:8000
directory=$PROJECT_DIR
user=$USER
autostart=true
autorestart=true
stderr_logfile=/var/log/adastra.err.log
stdout_logfile=/var/log/adastra.out.log
environment=PATH="$VENV_DIR/bin"
EOL

    echo "🔄 Reloading Supervisor..."
    sudo supervisorctl reread
    sudo supervisorctl update
    sudo supervisorctl start adastra

    echo "⚙️ Setting up Nginx HTTP-only configuration..."
    NGINX_FILE="/etc/nginx/sites-available/adastra_agent"

    sudo bash -c "cat > $NGINX_FILE" <<EOL
server {
    listen 80;
    server_name $DOMAIN $ROOT_DOMAIN;

    location /.well-known/acme-challenge/ {
        root $WEBROOT;
    }

    location /static/ {
        alias $PROJECT_DIR/static/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOL

    echo "🔗 Activating Nginx site..."
    sudo mkdir -p $WEBROOT
    sudo ln -sf $NGINX_FILE /etc/nginx/sites-enabled/
    sudo rm -f /etc/nginx/sites-enabled/default
    sudo nginx -t && sudo systemctl reload nginx

    echo "🔐 Obtaining SSL certificate..."
    sudo certbot certonly --webroot -w $WEBROOT -d $DOMAIN -d $ROOT_DOMAIN --non-interactive --agree-tos -m admin@$ROOT_DOMAIN

    echo "⚙️ Adding Nginx HTTPS configuration..."
    sudo bash -c "cat > $NGINX_FILE" <<EOL
# HTTP -> HTTPS redirect
server {
    listen 80;
    server_name $DOMAIN $ROOT_DOMAIN;

    location /.well-known/acme-challenge/ {
        root $WEBROOT;
    }

    location / {
        return 301 https://\$host\$request_uri;
    }
}

# HTTPS
server {
    listen 443 ssl;
    server_name $DOMAIN $ROOT_DOMAIN;

    ssl_certificate /etc/letsencrypt/live/$DOMAIN/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/$DOMAIN/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    location /static/ {
        alias $PROJECT_DIR/static/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOL

    echo "🔄 Reloading Nginx with HTTPS config..."
    sudo nginx -t && sudo systemctl reload nginx
fi

# -------------------
if [[ "$MODE" == "update" ]]; then
    echo "📦 Updating dependencies..."
    source $VENV_DIR/bin/activate
    pip install -r $PROJECT_DIR/requirements.txt

    echo "🔄 Restarting FastAPI application..."
    sudo supervisorctl restart adastra

    echo "🔐 Checking/renewing SSL certificate..."
    sudo certbot renew --quiet || true

    echo "🔄 Reloading Nginx..."
    sudo nginx -t && sudo systemctl reload nginx
fi

# -------------------
echo "===================================="
echo "🎉 Deploy completed!"
echo "🌍 Site address: https://$DOMAIN"
echo "===================================="