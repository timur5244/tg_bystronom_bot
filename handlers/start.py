from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from data import MAIN_MENU_KEYBOARD

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start с красивым приветствием"""
    user = update.effective_user
    
    # Красивое приветственное сообщение
    welcome_text = f"""
🎉 Добро пожаловать в тестовую систему компании «Быстроном», {user.first_name}!

🤖 Я - ваш помощник в процессе отбора кандидатов. Здесь вы можете:

📝 **Пройти тестирование** - проверьте свои знания и навыки
📚 **Изучить информацию** - узнайте больше о компании
ℹ️ **Получить ответы** - на частые вопросы кандидатов

✨ Выберите нужный раздел ниже, и мы начнем!

*Для возврата в главное меню в любой момент используйте команду /start*
    """
    
    # Создаем основную клавиатуру с красивыми кнопками
    keyboard = ReplyKeyboardMarkup(
        MAIN_MENU_KEYBOARD,
        resize_keyboard=True,
        input_field_placeholder="🎯 Выберите действие..."
    )
    
    # Создаем Inline-клавиатуру с кнопкой для контакт-центра
    inline_keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("📞 Связаться с Контакт-центром", url="https://t.me/bystrokon_bot")]
    ])
    
    # Отправляем приветственное сообщение с обеими клавиатурами
    await update.message.reply_text(
        welcome_text,
        reply_markup=keyboard,
        parse_mode='Markdown'
    )
    
    # Отправляем отдельное сообщение с кнопкой для контакт-центра
    contact_text = "💬 *Нужна помощь?*\nЕсли у вас возникли сложности или вопросы, наши специалисты всегда готовы помочь!"
    
    await update.message.reply_text(
        contact_text,
        reply_markup=inline_keyboard,
        parse_mode='Markdown'
    )

async def handle_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик главного меню"""
    text = update.message.text
    
    if text == "📝 Пройти тест":
        from handlers.test_menu import show_test_menu
        return await show_test_menu(update, context)
    elif text == "📚 База знаний":
        from handlers.knowledge_base import show_knowledge_base_menu
        return await show_knowledge_base_menu(update, context)
    elif text == "ℹ️ О нас":
        from handlers.about import show_about
        return await show_about(update, context)