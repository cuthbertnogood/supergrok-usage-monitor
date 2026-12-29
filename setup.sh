#!/usr/bin/env bash
# Интерактивный скрипт настройки SuperGrok Usage Monitor
# Можно запускать и вручную, и через Grok Build агента.

set -euo pipefail

echo "=== SuperGrok Usage Monitor Setup ==="

# Проверка auth.json
if [[ ! -f "${HOME}/.grok/auth.json" ]]; then
  echo "ERROR: ~/.grok/auth.json не найден."
  echo "Сначала выполни: grok login"
  exit 1
fi
echo "OK: найден ~/.grok/auth.json"

# Создание .env
if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Создан .env из шаблона"
fi

# Запрос токена
if ! grep -q "TELEGRAM_BOT_TOKEN=.\+" .env 2>/dev/null || grep -q "TELEGRAM_BOT_TOKEN=123456:" .env; then
  read -rp "Введи TELEGRAM_BOT_TOKEN от @BotFather: " token
  # Простая замена (для macOS/Linux)
  if [[ "$OSTYPE" == "darwin"* ]]; then
    sed -i '' "s|^TELEGRAM_BOT_TOKEN=.*|TELEGRAM_BOT_TOKEN=${token}|" .env
  else
    sed -i "s|^TELEGRAM_BOT_TOKEN=.*|TELEGRAM_BOT_TOKEN=${token}|" .env
  fi
fi

# Запрос user id
if ! grep -q "ALLOWED_USER_IDS=.\+" .env 2>/dev/null || grep -q "ALLOWED_USER_IDS=123456789" .env; then
  read -rp "Введи свой Telegram user id (или несколько через запятую): " uids
  if [[ "$OSTYPE" == "darwin"* ]]; then
    sed -i '' "s|^ALLOWED_USER_IDS=.*|ALLOWED_USER_IDS=${uids}|" .env
  else
    sed -i "s|^ALLOWED_USER_IDS=.*|ALLOWED_USER_IDS=${uids}|" .env
  fi
fi

echo ""
echo "=== .env готов ==="
grep -E "^(TELEGRAM_BOT_TOKEN|ALLOWED_USER_IDS)=" .env | sed 's/TELEGRAM_BOT_TOKEN=.*/TELEGRAM_BOT_TOKEN=***hidden***/'

echo ""
echo "Выбери способ запуска:"
echo "1) Docker (docker compose up -d --build)"
echo "2) Напрямую (python main.py)"
read -rp "Введи 1 или 2 [по умолчанию 1]: " choice
choice=${choice:-1}

if [[ "$choice" == "1" ]]; then
  if command -v docker &>/dev/null; then
    docker compose up -d --build
    echo ""
    echo "Бот запущен в Docker. Логи: docker compose logs -f"
  else
    echo "Docker не найден. Запускаю напрямую..."
    pip install -r requirements.txt
    python main.py
  fi
else
  pip install -r requirements.txt
  python main.py
fi
