import os
import sys
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)
log = logging.getLogger("youtubebot")

def mask_token(t: str) -> str:
    if not t:
        return ""
    # Показываем только первые и последние 4 символа
    return t[:4] + "..." + t[-4:]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Я запущен и слушаю. Команды: /help /id /status /ping")

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "/start — проверить, что бот жив\n"
        "/help — помощь\n"
        "/id — покажу твой chat_id\n"
        "/status — статус бота и вебхука\n"
        "/ping — тестовый ответ\n"
        "Напиши любой текст — повторю."
    )

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message and update.message.text:
        await update.message.reply_text(update.message.text)

async def cmd_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat = update.effective_chat
    await update.message.reply_text(f"chat_id: {chat.id}")

async def cmd_ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("pong")

async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        info = await context.bot.get_webhook_info()
        text = (
            f"Webhook url: {info.url or '-'}\n"
            f"Has custom certificate: {info.has_custom_certificate}\n"
            f"Pending updates: {info.pending_update_count}\n"
            f"IP address: {info.ip_address or '-'}\n"
            f"Last error: {info.last_error_message or '-'}"
        )
    except Exception as e:
        text = f"get_webhook_info error: {e}"
    await update.message.reply_text(text)

async def on_start(app: Application):
    token = os.getenv("TELEGRAM_BOT_TOKEN", "")
    log.info("Starting with token: %s", mask_token(token))
    # Снимем вебхук — иначе long polling не работает
    try:
        ok = await app.bot.delete_webhook(drop_pending_updates=True)
        log.info("delete_webhook: %s", ok)
    except Exception as e:
        log.warning("delete_webhook failed: %s", e)
    try:
        me = await app.bot.get_me()
        log.info("Polling as @%s (id=%s)", me.username, me.id)
        admin = os.getenv("ADMIN_CHAT_ID")
        if admin and admin.isdigit() and int(admin) != 0:
            try:
                await app.bot.send_message(chat_id=int(admin), text=f"Бот @%s запущен и слушает." % me.username)
            except Exception as e:
                log.warning("Failed to notify ADMIN_CHAT_ID: %s", e)
    except Exception as e:
        log.error("get_me failed: %s", e)

def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        log.error("Env var TELEGRAM_BOT_TOKEN is missing. Set it in Railway → Variables.")
        sys.exit(78)

    app = Application.builder().token(token).post_init(on_start).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("id", cmd_id))
    app.add_handler(CommandHandler("status", cmd_status))
    app.add_handler(CommandHandler("ping", cmd_ping))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo))

    log.info("Starting long polling...")
    app.run_polling(allowed_updates=Update.ALL_TYPES, poll_interval=1.0, stop_signals=None)

if __name__ == "__main__":
    main()
