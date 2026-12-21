#!/usr/bin/env python3
"""
Telegram bot for SuperGrok usage monitoring.
Supports polling (default) and webhook mode.
Sends alerts when weekly usage crosses thresholds.
"""

import os
import logging
import asyncio
from typing import Set, Optional

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

from grok_usage import get_supergrok_usage, format_usage

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
ALLOWED_IDS_RAW = os.getenv("ALLOWED_USER_IDS", "")
ALLOWED_USER_IDS: Set[int] = set()

if ALLOWED_IDS_RAW:
    ALLOWED_USER_IDS = {int(x.strip()) for x in ALLOWED_IDS_RAW.split(",") if x.strip().isdigit()}

# Webhook settings
WEBHOOK_URL = os.getenv("WEBHOOK_URL")          # e.g. https://yourdomain.com/webhook
WEBHOOK_LISTEN = os.getenv("WEBHOOK_LISTEN", "0.0.0.0")
WEBHOOK_PORT = int(os.getenv("WEBHOOK_PORT", "8080"))
WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "/webhook")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")    # optional secret token

# Alerts
ALERT_INTERVAL_MIN = int(os.getenv("ALERT_INTERVAL_MIN", "15"))
ALERT_THRESHOLDS = [float(x) for x in os.getenv("ALERT_THRESHOLDS", "70,85,95").split(",") if x.strip()]

# In-memory state for last notified threshold per chat (simple, resets on restart)
last_notified: dict[int, float] = {}


def is_allowed(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True
    return user_id in ALLOWED_USER_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("Access denied.")
        return
    await update.message.reply_text(
        "Привет! Я показываю текущий еженедельный лимит SuperGrok.\n"
        "Команды:\n/usage — показать статус\n/help — справка\n\n"
        f"Уведомления при пересечении {', '.join(map(str, ALERT_THRESHOLDS))}% включены."
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        return
    await update.message.reply_text(
        "/usage или /status — текущий процент использования еженедельного пула SuperGrok\n"
        "/start — это сообщение\n\n"
        f"Автоматические уведомления: каждые {ALERT_INTERVAL_MIN} мин при прохождении порогов {ALERT_THRESHOLDS}."
    )


async def usage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("Access denied.")
        return

    await update.message.chat.send_action("typing")
    try:
        data = get_supergrok_usage()
        text = format_usage(data)
        await update.message.reply_text(text, parse_mode="Markdown")
    except Exception as e:
        logger.exception("Failed to fetch usage")
        await update.message.reply_text(f"Ошибка: {e}\n\nПроверьте, что сделан `grok login` и файл ~/.grok/auth.json доступен.")


async def check_and_alert(app: Application):
    """Background task: check usage and notify if thresholds crossed."""
    while True:
        try:
            data = get_supergrok_usage()
            pct = data.get("percent_used")
            if pct is None:
                logger.warning("percent_used is None, skipping alert check")
            else:
                text = format_usage(data)
                for uid in ALLOWED_USER_IDS or []:
                    last = last_notified.get(uid, 0)
                    for thr in sorted(ALERT_THRESHOLDS):
                        if pct >= thr > last:
                            msg = f"⚠️ SuperGrok использовано **{pct:.1f}%** (порог {thr}%)\n\n{text}"
                            try:
                                await app.bot.send_message(chat_id=uid, text=msg, parse_mode="Markdown")
                                last_notified[uid] = thr
                                logger.info(f"Alerted {uid} at {thr}% (current {pct:.1f}%)")
                            except Exception as e:
                                logger.error(f"Failed to send alert to {uid}: {e}")
                            break  # only one threshold per check
        except Exception as e:
            logger.exception(f"Alert check failed: {e}")

        await asyncio.sleep(ALERT_INTERVAL_MIN * 60)


def main():
    if not BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN not set. See .env.example")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler(["usage", "status"], usage))

    # Start background alert checker
    if ALLOWED_USER_IDS:
        async def post_init(application: Application):
            asyncio.create_task(check_and_alert(application))
        app.post_init = post_init
        logger.info(f"Alert checker enabled (every {ALERT_INTERVAL_MIN} min, thresholds {ALERT_THRESHOLDS})")
    else:
        logger.warning("ALLOWED_USER_IDS empty — alerts disabled (set user IDs to receive notifications)")

    if WEBHOOK_URL:
        logger.info(f"Starting in WEBHOOK mode on {WEBHOOK_LISTEN}:{WEBHOOK_PORT}{WEBHOOK_PATH}")
        app.run_webhook(
            listen=WEBHOOK_LISTEN,
            port=WEBHOOK_PORT,
            url_path=WEBHOOK_PATH.lstrip("/"),
            webhook_url=WEBHOOK_URL,
            secret_token=WEBHOOK_SECRET,
            allowed_updates=Update.ALL_TYPES,
        )
    else:
        logger.info("Starting in POLLING mode")
        app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
