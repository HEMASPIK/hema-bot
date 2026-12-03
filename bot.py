import logging
import re
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler,
    filters, ContextTypes, CallbackQueryHandler
)

BOT_TOKEN = "8895585506:AAGaIhvCcUcsAhbebfk7yLlr9KKoSPY_Hag"
ADMIN_ID = 5254923258

user_data = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_data[user_id] = {"last_text_time": datetime.min}
    await update.message.reply_text(
        "Привет, это поддержка канала HEMASPIK SELL. "
        "Напиши свой вопрос, постараюсь ответить максимально быстро!"
    )

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    text = update.message.text
    now = datetime.now()

    if user_id == ADMIN_ID:
        if update.message.reply_to_message:
            original = update.message.reply_to_message.text or ""
            match = re.search(r'ID:\s*(\d+)', original)
            if match:
                target_id = int(match.group(1))
                await context.bot.send_message(
                    chat_id=target_id,
                    text=f"Ответ продавца:\n{text}"
                )
                await update.message.reply_text("Отправлено.")
                return
        await update.message.reply_text("Чтобы ответить, сделай Reply на сообщение с вопросом.")
        return

    data = user_data.get(user_id, {})
    last_time = data.get("last_text_time", datetime.min)
    delta = (now - last_time).total_seconds()
    if delta < 20:
        await update.message.reply_text(f"Подожди {int(20 - delta)} сек.")
        return

    if user_id not in user_data:
        user_data[user_id] = {}
    user_data[user_id]["last_text_time"] = now

    lower_text = text.lower()

    if any(w in lower_text for w in ["оплат", "купить", "покуп", "плат"]):
        await update.message.reply_text(
            "Все сделки происходят на сайте FunPay. Нажми кнопку «КУПИТЬ» в карточке товара, "
            "тебя перекинет на FunPay для безопасной оплаты.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("Связаться с продавцом", callback_data="contact_seller")
            ]])
        )
        return

    if any(w in lower_text for w in ["отзыв", "обман", "кидал"]):
        await update.message.reply_text(
            "Отзывы на картинках до 30.10.2026 я брал со своего аккаунта Playerok. "
            "Все остальные отзывы — с моего аккаунта FunPay. Отзывы, которые я пересылаю от других людей, — "
            "это отзывы о выдаче призов с розыгрышей.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("Связаться с продавцом", callback_data="contact_seller")
            ]])
        )
        return

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=f"Вопрос от @{update.effective_user.username or 'без_юзернейма'} (ID: {user_id}):\n{text}"
    )
    await update.message.reply_text("Передал продавцу, ожидай ответа.")

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.data == "contact_seller":
        await query.edit_message_text("Хорошо, задай свой вопрос для продавца.")

async def handle_sticker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Стикеры запрещены. Напиши текстом.")

async def handle_media(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.forward(chat_id=ADMIN_ID)
        await update.message.reply_text("Файл передан продавцу.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.Sticker.ALL, handle_sticker))
    app.add_handler(MessageHandler(filters.PHOTO | filters.Document.ALL, handle_media))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    print("Бот запущен...")
    app.run_polling()