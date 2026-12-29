# SuperGrok Usage Monitor

Telegram-бот и CLI для мониторинга **еженедельного лимита SuperGrok**.

Использует тот же endpoint, что и Grok CLI (`/usage`).

## Быстрый старт для Grok Build агента

Агент автоматически читает `AGENTS.md`.

Просто скажи агенту:

> Настрой этот репозиторий как мониторинг SuperGrok и запусти бота

Агент следует инструкциям из `AGENTS.md`.

## Ручная настройка

```bash
# Скрипт спросит токен и запустит
bash setup.sh

# Или вручную
cp .env.example .env
# заполни TELEGRAM_BOT_TOKEN и ALLOWED_USER_IDS
docker compose up -d --build
```

## Команды бота

- `/start` — приветствие
- `/usage` или `/status` — текущий процент и дата сброса
- `/help` — справка

## Уведомления

Бот сам пишет при прохождении 70%, 85%, 95% (настраивается в `.env`).

## Docker

```bash
docker compose up -d --build
docker compose logs -f
```

Контейнер читает `~/.grok/auth.json` с хоста.

## Webhook

Задай в `.env`:

```
WEBHOOK_URL=https://yourdomain.com/webhook
```

## Важно

- Нужен выполненный `grok login`
- Endpoint неофициальный — может измениться
- Не коммить `.env`

## Лицензия

MIT
