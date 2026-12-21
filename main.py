#!/usr/bin/env python3
"""
Telegram bot for SuperGrok usage monitoring.
"""

import os
import logging
from typing import Set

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


def is_allowed(user_id: int) -> bool:
    if not ALLOWED_USER_IDS:
        return True  # open if not configured
    return user_id in ALLOWED_USER_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("Access denied.")
        return
    await update.message.reply_text(
        "Привет! Я показываю текущий еженедельный лимит SuperGrok.\n"
        "Команды:\n/usage — показать статус\n/help — справка"
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update.effective_user.id):
        return
    await update.message.reply_text(
        "/usage или /status — текущий процент использования еженедельного пула SuperGrok\n"
        "/start — это сообщение"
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


def main():
    if not BOT_TOKEN:
        raise SystemExit("TELEGRAM_BOT_TOKEN not set. See .env.example")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler(["usage", "status"], usage))

    logger.info("Bot started")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
