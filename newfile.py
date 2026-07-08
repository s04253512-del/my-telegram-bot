import os
import threading
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from flask import Flask

BOT_TOKEN = "8818262930:AAEndcr0lLQ2Sam7lldGuFuvwVPp4S_FvVg"
SELLER_USERNAME = "@ceosko"

SERVICES = {
    "osint": ("OSINT - сбор данных по юзернейму", 500, 150),
    "recon": ("Разведка - анализ активности", 750, 200),
    "deep": ("Deep-поиск - утечки и архивы", 1200, 350),
    "social": ("Социальная инженерия - верификация", 900, 250),
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await show_main_menu(update, context)

async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    keyboard = []
    for key, (name, price_rub, price_stars) in SERVICES.items():
        keyboard.append([InlineKeyboardButton(
            f"{name} - {price_rub} руб / {price_stars} stars", 
            callback_data=key
        )])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if update.callback_query:
        await update.callback_query.edit_message_text(
            "Выберите услугу:",
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            "Выберите услугу:",
            reply_markup=reply_markup
        )

async def service_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    
    service_key = query.data
    
    if service_key == "back_to_menu":
        await show_main_menu(update, context)
        return
    
    service_name, price_rub, price_stars = SERVICES.get(service_key, (None, None, None))
    
    if not service_name:
        await query.edit_message_text("Услуга не найдена. Нажмите /start")
        return
    
    message = (
        f"{service_name}\n\n"
        f"Стоимость:\n"
        f"   {price_rub} рублей\n"
        f"   {price_stars} Telegram Stars\n\n"
        f"Для заказа напишите продавцу:\n"
        f"{SELLER_USERNAME}\n\n"
        f"После оплаты продавец предоставит результат."
    )
    
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("Написать продавцу", url=f"https://t.me/{SELLER_USERNAME[1:]}")],
        [InlineKeyboardButton("⬅️ Назад в меню", callback_data="back_to_menu")]
    ])
    
    await query.edit_message_text(
        message, 
        reply_markup=keyboard
    )

def run_bot():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(service_callback))
    print("Бот запущен. Продавец: ceosko")
    app.run_polling()

flask_app = Flask(__name__)

@flask_app.route('/')
def health_check():
    return "Бот работает!"

def main():
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.start()
    port = int(os.environ.get('PORT', 5000))
    flask_app.run(host='0.0.0.0', port=port)

if __name__ == "__main__":
    main()
