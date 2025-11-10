from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from data import knowledge_base_articles, MAIN_MENU_KEYBOARD

KB_KEYBOARD = [
    ["🏢 Вводное обучение", "Продавцы ГО"],
    ["Сотрудники торгового зала", "Кассиры",
     "Производство", "Руководители",
      "🔙 Назад"]
]

async def show_knowledge_base_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает меню базы знаний"""
    text = "📚 База знаний\n\nВыберите интересующую вас тему:"
    keyboard = ReplyKeyboardMarkup(KB_KEYBOARD, resize_keyboard=True)
    await update.message.reply_text(text, reply_markup=keyboard)

async def handle_knowledge_base(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик выбора статьи базы знаний"""
    text = update.message.text
    
    if text == "🔙 Назад":
        from handlers.start import start_command
        return await start_command(update, context)
    
    article_key = {
        "🏢 Вводное обучение": "vvod",
        "Продавцы ГО": "go", 
        "Сотрудники торгового зала": "tz",
        "Кассиры": "ks",
        "Производство": "po",
        "Руководители":"Руководы"
    }.get(text)
    
    if article_key and article_key in knowledge_base_articles:
        await update.message.reply_text(knowledge_base_articles[article_key])