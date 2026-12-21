# SuperGrok Usage Monitor

Telegram-bot и CLI для мониторинга **еженедельного лимита SuperGrok** (procent использования, дата сброса).

Использует тот же endpoint, что и Grok CLI (`/usage`):

```
GET https://cli-chat-proxy.grok.com/v1/billing?format=credits
Authorization: Bearer <токен из ~/.grok/auth.json>
X-XAI-Token-Auth: xai-grok-cli
```

## Быстрый старт (Telegram-bot)

1. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

2. Создайте бота у [@BotFather](https://t.me/BotFather) и получите токен.

3. Скопируйте `.env.example` в `.env` и заполните:
   ```
   TELEGRAM_BOT_TOKEN=your_bot_token_here
   ALLOWED_USER_IDS=123456789,987654321   # опционально, ваш Telegram user id
   ```

4. Убедитесь, что вы залогинены в Grok CLI:
   ```bash
   grok login
   ```
   Токен должен лежать в `~/.grok/auth.json`.

5. Запустите бота:
   ```bash
   python main.py
   ```

### Команды бота

- `/start` — приветствие
- `/usage` или `/status` — текущий процент и дата сброса
- `/help` — справка

## CLI-режим

```bash
python grok_usage.py
```

Или импортируйте функцию `get_supergrok_usage()` в свой код.

## Важно

- Endpoint **неофициальный** (internal CLI proxy). Может измениться.
- Токен из `auth.json` имеет срок жизни. Бот пытается его прочитать каждый раз. При 401 — перелогиньтесь (`grok login`).
- Не коммитьте `.env` и `auth.json`.

## Лицензия

MIT
