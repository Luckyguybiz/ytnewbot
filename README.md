# youtubebot (debug build)

Бот с дополнительной диагностикой:
- Логирует маскированный токен при старте
- Снимает webhook (`delete_webhook(drop_pending_updates=True)`)
- Логирует `Polling as @username`
- Опционально шлёт сообщение `ADMIN_CHAT_ID` при запуске
- Команды: /start /help /id /status /ping

## Переменные окружения
- `TELEGRAM_BOT_TOKEN` (обязательно)
- `ADMIN_CHAT_ID` (необязательно)

## Деплой
- Dockerfile запускает `python bot.py` (unexposed service ок)
- В Railway: Root Directory → папка с этими файлами, Variables → TELEGRAM_BOT_TOKEN
