from telegram import Update, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from data import about_company_data, ABOUT_MENU_KEYBOARD

async def show_about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает главное меню раздела 'О нас'"""
    text = f"""
{about_company_data['main']['title']}

{about_company_data['main']['description']}

📖 *В этом разделе вы найдете:*
• ❓ Ответы на частые вопросы
• 💼 Информацию о карьере в компании  
• 📊 Процедуры аттестации
• 👥 Программу рекомендаций

🎯 *Выберите интересующий раздел:*
    """
    
    keyboard = ReplyKeyboardMarkup(ABOUT_MENU_KEYBOARD, resize_keyboard=True)
    await update.message.reply_text(text, reply_markup=keyboard, parse_mode='Markdown')

async def show_career_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает меню раздела 'Карьера'"""
    career_keyboard = [
        ["📋 Вакансии", "📈 Карьерный рост"],
        ["🔙 Назад к 'О нас'"]
    ]
    
    text = "💼 Карьера\n\nВыберите подраздел:"
    
    await update.message.reply_text(
        text, 
        reply_markup=ReplyKeyboardMarkup(career_keyboard, resize_keyboard=True)
    )

async def handle_about_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает выбор в меню 'О нас'"""
    text = update.message.text
    
    if text == "🔙 Назад":
        from handlers.start import start_command
        return await start_command(update, context)
    
    elif text == "❓ Часто задаваемые вопросы":
        await show_faq(update, context)
    
    elif text == "💼 Карьера":
        await show_career_menu(update, context)
    
    elif text == "📊 Аттестация":
        await show_attestation(update, context)
    
    elif text == "👥 Программа 'Приведи друга'":
        await show_referral_program(update, context)

async def handle_career_submenu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает подменю раздела 'Карьера'"""
    text = update.message.text
    
    if text == "🔙 Назад к 'О нас'":
        return await show_about(update, context)
    
    elif text == "📋 Вакансии":
        await show_vacancies(update, context)
    
    elif text == "📈 Карьерный рост":
        await show_career_growth(update, context)

async def show_faq(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает раздел с часто задаваемыми вопросами"""
    faq_data = about_company_data['faq']
    
    text = f"{faq_data['title']}\n\n"
    
    for i, item in enumerate(faq_data['questions'], 1):
        text += f"{i}. {item['question']}\n"
        text += f"{item['answer']}\n\n"
    
    await update.message.reply_text(text, reply_markup=ReplyKeyboardMarkup(ABOUT_MENU_KEYBOARD, resize_keyboard=True))

async def show_vacancies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает вакансии"""
    vacancies_data = about_company_data['career']['sections']['vacancies']
    
    text = f"{vacancies_data['title']}\n\n{vacancies_data['content']}"
    
    career_keyboard = [
        ["📋 Вакансии", "📈 Карьерный рост"],
        ["🔙 Назад к 'О нас'"]
    ]
    
    await update.message.reply_text(
        text, 
        reply_markup=ReplyKeyboardMarkup(career_keyboard, resize_keyboard=True)
    )

async def show_career_growth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает карьерный рост"""
    growth_data = about_company_data['career']['sections']['growth']
    
    text = f"{growth_data['title']}\n\n{growth_data['content']}"
    
    career_keyboard = [
        ["📋 Вакансии", "📈 Карьерный рост"],
        ["🔙 Назад к 'О нас'"]
    ]
    
    await update.message.reply_text(
        text, 
        reply_markup=ReplyKeyboardMarkup(career_keyboard, resize_keyboard=True)
    )

async def show_attestation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает раздел аттестации"""
    attestation_data = about_company_data['attestation']
    
    text = f"{attestation_data['title']}\n\n{attestation_data['content']}"
    
    await update.message.reply_text(text, reply_markup=ReplyKeyboardMarkup(ABOUT_MENU_KEYBOARD, resize_keyboard=True))

async def show_referral_program(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает программу 'Приведи друга'"""
    referral_data = about_company_data['referral']
    
    text = f"{referral_data['title']}\n\n{referral_data['content']}"
    
    await update.message.reply_text(text, reply_markup=ReplyKeyboardMarkup(ABOUT_MENU_KEYBOARD, resize_keyboard=True))