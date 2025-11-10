from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from data import TEST_MENU_KEYBOARD

async def show_test_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает меню выбора теста с красивым описанием"""
    text = """
🧪 *Доступные тесты:*

• 🧾 *Вводный тест* 
  _Основные знания о компании и стандартах работы_
  ⏱ 10 случайных вопросов

• 📊 *Тест ПГО* 
  _Профессиональные вопросы для продавцов гастрономического отдела_
  ⏱ 10 случайных вопросов

• 📊 *Тест СТЗ* 
  _Профессиональные вопросы для сотрудников торгового зала_
  ⏱ 10 случайных вопросов

🎯 *Выберите тест для начала:*
    """
    
    keyboard = ReplyKeyboardMarkup(TEST_MENU_KEYBOARD, resize_keyboard=True)
    await update.message.reply_text(text, reply_markup=keyboard, parse_mode='Markdown')

async def handle_test_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает выбор типа теста"""
    text = update.message.text
    
    if text == "🔙 Назад":
        from handlers.start import start_command
        return await start_command(update, context)
    
    elif text == "🧾 Вводный тест":
        from handlers.intro_test import start_intro_test
        return await start_intro_test(update, context)
    
    elif text == "📊 Тест ПГО":
        from handlers.pgo_test import start_pgo_test
        return await start_pgo_test(update, context)
    
    elif text == "📋 Тест 'Стандарты работы'":
        from handlers.stz_test import start_work_standards_test
        return await start_work_standards_test(update, context)