# AGENTS.md — инструкции для Grok Build агента

Этот репозиторий — Telegram-бот для мониторинга еженедельного лимита SuperGrok.

Когда тебя просят настроить этот мониторинг — следуй этим шагам точно.

## Цель

Запустить бота, который:
- Отвечает на команды `/usage` и `/status` в Telegram
- Сам присылает уведомления, когда использование пересекает 70%, 85%, 95%
- Читает токен из `~/.grok/auth.json` (нужен `grok login`)

## Обязательные данные от пользователя

Перед запуском запроси у пользователя:

1. **TELEGRAM_BOT_TOKEN** — токен бота от @BotFather
2. **ALLOWED_USER_IDS** — твой Telegram user id (или несколько через запятую). Без этого уведомления не придут.

Узнать свой id можно через @userinfobot или @getidsbot.

## Предварительные проверки

1. Проверь, что есть `~/.grok/auth.json`:
   ```bash
   test -f ~/.grok/auth.json && echo "OK: auth.json exists" || echo "FAIL: run 'grok login' first"
   ```
2. Если файла нет — попроси пользователя выполнить `grok login` и дождись завершения.

## Рекомендуемый способ запуска — Docker

```bash
# 1. Создай .env
cp .env.example .env

# 2. Заполни токен и ID (или попроси пользователя и запиши сам)
echo "TELEGRAM_BOT_TOKEN=<токен>" >> .env
echo "ALLOWED_USER_IDS=<id>" >> .env

# 3. Запусти
docker compose up -d --build

# 4. Проверь логи
docker compose logs -f
```

Контейнер монтирует `~/.grok` с хоста (только чтение).

## Альтернатива — без Docker

```bash
pip install -r requirements.txt
cp .env.example .env
# заполни .env
python main.py
```

## Webhook (опционально)

Если нужен webhook вместо polling — запроси у пользователя публичный HTTPS URL и добавь в `.env`:

```
WEBHOOK_URL=https://yourdomain.com/webhook
WEBHOOK_PORT=8080
WEBHOOK_PATH=/webhook
```

## Проверка работы

После запуска попроси пользователя написать боту `/start` и `/usage`.

Если бот отвечает — настройка завершена.

## Важные файлы

- `main.py` — точка входа бота
- `grok_usage.py` — логика получения usage
- `docker-compose.yml` — рекомендуемый способ деплоя
- `.env.example` — шаблон переменных

## Ограничения

- Endpoint billing **неофициальный**. При 401 или изменении формата — нужно будет обновить токен (`grok login`) или подправить парсер.
- Не коммить `.env` и `auth.json`.
