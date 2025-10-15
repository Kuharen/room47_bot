# -*- coding: utf-8 -*-
# ROOM.47 — минимальный бот-заказов без посредников
# pip install -r requirements.txt

import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes,
    filters
)

# ⚙️ ТВОИ НАСТРОЙКИ:
BOT_TOKEN = "8311404867:AAHRvRbdVbm94htJ0rVN7Z52y44r9fr821s"  # токен бота из @BotFather
ADMIN_CHAT_ID = 1591691451  # твой chat_id из @userinfobot
CHANNEL_USERNAME = "room47_ru"  # имя канала без @

def post_link_from_param(param: str | None) -> str | None:
    if param and param.startswith("p") and param[1:].isdigit():
        return f"https://t.me/{CHANNEL_USERNAME}/{param[1:]}"
    return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    param = context.args[0] if context.args else None
    context.user_data["source_param"] = param
    context.user_data["post_link"] = post_link_from_param(param)

    hello = [
        "👋 Привет! Это ROOM.47.",
        "Напиши модель, размер (EU) и город доставки — оформим заявку."
    ]
    if context.user_data["post_link"]:
        hello.insert(1, f"Вы открыли бота из поста: {context.user_data['post_link']}")
    await update.message.reply_text("\n".join(hello))

async def relay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    link = context.user_data.get("post_link")
    param = context.user_data.get("source_param", "—")

    head = (
        "🆕 Заявка ROOM.47\n"
        f"Клиент: @{u.username or '—'} (id {u.id})\n"
        f"Источник: {param}\n"
        f"Пост: {link or '—'}"
    )

    try:
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=head,
                                       reply_markup=InlineKeyboardMarkup(
                                           [[InlineKeyboardButton("Открыть пост", url=link)]] if link else []
                                       ))
        await update.effective_message.copy(chat_id=ADMIN_CHAT_ID)
    except Exception as e:
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=f"Ошибка пересылки: {e}")

    await update.effective_message.reply_text(
        "✅ Спасибо! Заявка отправлена менеджеру ROOM.47.\n"
        "Обычно отвечаем в течение 10–15 минут."
    )

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(~filters.COMMAND, relay))
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
