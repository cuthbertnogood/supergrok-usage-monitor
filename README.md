# SuperGrok Usage Monitor

Telegram-bot и CLI для мониторинга **еженедельного лимита SuperGrok** (procent использования, дата сброса).

Использует тот же endpoint, что и Grok CLI (`/usage`):

```
GET https://cli-chat-proxy.grok.com/v1/billing?format=credits
Authorization: Bearer <токен из ~/.grok/auth.json>
X-XAI-Token-Auth: xai-grok-cli
```

## Быстрый старт (polling)

```bash
git clone https://github.com/cuthbertnogood/supergrok-usage-monitor
cd supergrok-usage-monitor
pip install -r requirements.txt
cp .env.example .env
# заполни TELEGRAM_BOT_TOKEN и ALLOWED_USER_IDS
python main.py
```

Перед запуском должен быть выполнен `grok login`.

### Команды

- `/start` — приветствие
- `/usage` или `/status` — текущий процент и дата сброса
- `/help` — справка

## Webhook-режим

1. В `.env` укажите:
   ```
   WEBHOOK_URL=https://yourdomain.com/webhook
   WEBHOOK_PORT=8080
   WEBHOOK_PATH=/webhook
   WEBHOOK_SECRET=your-random-secret   # опционально
   ```

2. Пробросьте HTTPS-трафик на порт бота (например через nginx, Caddy, Cloudflare Tunnel, ngrok и т.д.).

3. Запустите — бот сам зарегистрирует webhook.

## Уведомления о лимите

Если задан `ALLOWED_USER_IDS`, бот раз в `ALERT_INTERVAL_MIN` минут (по умолчанию 15) проверяет процент и отправляет сообщение при пересечении порогов из `ALERT_THRESHOLDS` (70, 85, 95 по умолчанию).

Состояние порогов хранится в памяти (сбрасывается при перезапуске). Не спамит одним и тем же порогом повторно.

## Docker

```bash
cp .env.example .env
# заполни токен и ID
docker compose up -d --build
```

Контейнер монтирует `~/.grok` с хоста (только чтение). Для webhook-режима пробросьте порт 8080 наружу и укажите публичный `WEBHOOK_URL`.

## CLI-режим

```bash
python grok_usage.py
```

Или импортируйте `get_supergrok_usage()`.

## Важно

- Endpoint **неофициальный** (internal CLI proxy). Может измениться.
- Токен из `auth.json` имеет срок жизни. При 401 — перелогиньтесь (`grok login`).
- Не коммитьте `.env` и `auth.json`.
- Для уведомлений обязательно укажите `ALLOWED_USER_IDS`.

## Лицензия

MIT
