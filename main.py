import logging
from telegram.ext import Application, MessageHandler, filters, CommandHandler, ConversationHandler
from config import BOT_TOKEN
# Импортируем обработчики
from handlers.start import start_command, handle_main_menu
from handlers.knowledge_base import show_knowledge_base_menu, handle_knowledge_base
from handlers.test_menu import show_test_menu, handle_test_menu
from handlers.intro_test import start_intro_test, register_name_intro, register_phone_intro, register_position_intro, register_store_intro, handle_intro_answer, cancel_intro_test
from handlers.pgo_test import start_pgo_test, register_name_pgo, register_phone_pgo, register_position_pgo, register_store_pgo, handle_answer_pgo, cancel_pgo_test
from handlers.stz_test import start_work_standards_test, register_name_work_standards, register_phone_work_standards, register_position_work_standards, register_store_work_standards, handle_work_standards_answer, cancel_work_standards_test
from handlers.about import show_about, handle_about_menu, show_career_menu, handle_career_submenu
from states import REGISTER_NAME, REGISTER_PHONE, REGISTER_POSITION, REGISTER_STORE, TEST_IN_PROGRESS, MULTIPLE_CHOICE_SELECTION  # ← Добавляем импорт
from telegram import BotCommand
# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

async def set_bot_commands(application: Application):
    """Устанавливает команды меню для бота"""
    commands = [
        BotCommand("start", "🔄 Главное меню"),
        BotCommand("cancel", "❌ Отменить текущее действие"),
    ]
    await application.bot.set_my_commands(commands)

def main():
    """Запуск бота"""
    application = Application.builder().token(BOT_TOKEN).build()
    # В функции main() добавляем обработчик команды /start:
    application.add_handler(CommandHandler("start", start_command))
    # Устанавливаем команды бота при запуске
    application.post_init = set_bot_commands
    # ConversationHandler для вводного теста
    intro_test_conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Text(["🧾 Вводный тест"]), start_intro_test)],
        states={
            REGISTER_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_name_intro),
                CommandHandler("cancel", cancel_intro_test)
            ],
            REGISTER_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_phone_intro),
                CommandHandler("cancel", cancel_intro_test)
            ],
            REGISTER_POSITION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_position_intro),
                CommandHandler("cancel", cancel_intro_test)
            ],
            REGISTER_STORE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_store_intro),
                CommandHandler("cancel", cancel_intro_test)
            ],
            TEST_IN_PROGRESS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_intro_answer),
                CommandHandler("cancel", cancel_intro_test)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_intro_test)]
    )
    
    # ConversationHandler для теста ПГО
    pgo_test_conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Text(["📊 Тест ПГО"]), start_pgo_test)],
        states={
            REGISTER_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_name_pgo),
                CommandHandler("cancel", cancel_pgo_test)
            ],
            REGISTER_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_phone_pgo),
                CommandHandler("cancel", cancel_pgo_test)
            ],
            REGISTER_POSITION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_position_pgo),
                CommandHandler("cancel", cancel_pgo_test)
            ],
            REGISTER_STORE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_store_pgo),
                CommandHandler("cancel", cancel_pgo_test)
            ],
            TEST_IN_PROGRESS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer_pgo),
                CommandHandler("cancel", cancel_pgo_test)
            ],
             MULTIPLE_CHOICE_SELECTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_answer_pgo),
                CommandHandler("cancel", cancel_pgo_test)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_pgo_test)]
    )
    
    # ConversationHandler для теста "Стандарты работы"
    work_standards_conv_handler = ConversationHandler(
        entry_points=[MessageHandler(filters.Text(["📊 Тест СТЗ"]), start_work_standards_test)],
        states={
            REGISTER_NAME: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_name_work_standards),
                CommandHandler("cancel", cancel_work_standards_test)
            ],
            REGISTER_PHONE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_phone_work_standards),
                CommandHandler("cancel", cancel_work_standards_test)
            ],
            REGISTER_POSITION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_position_work_standards),
                CommandHandler("cancel", cancel_work_standards_test)
            ],
            REGISTER_STORE: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, register_store_work_standards),
                CommandHandler("cancel", cancel_work_standards_test)
            ],
            TEST_IN_PROGRESS: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_work_standards_answer),
                CommandHandler("cancel", cancel_work_standards_test)
            ],
            MULTIPLE_CHOICE_SELECTION: [  # ← Используем импортированное состояние
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_work_standards_answer),
                CommandHandler("cancel", cancel_work_standards_test)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_work_standards_test)]
    )
    
    # Регистрируем обработчики
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(intro_test_conv_handler)
    application.add_handler(pgo_test_conv_handler)
    application.add_handler(work_standards_conv_handler)
    
    # Обработчики главного меню
    application.add_handler(MessageHandler(filters.Text(["📚 База знаний", "ℹ️ О нас"]), handle_main_menu))
    
    # Обработчики меню тестов
    application.add_handler(MessageHandler(filters.Text(["📝 Пройти тест"]), show_test_menu))
    application.add_handler(MessageHandler(filters.Text([
        "🧾 Вводный тест", "📊 Тест ПГО", "📊 Тест СТЗ", "🔙 Назад"
    ]), handle_test_menu))
    
    # Обработчики базы знаний
    application.add_handler(MessageHandler(filters.Text(["🏢 Культура компании", "🎁 Бенефиты", "🚀 Онбординг", "🔙 Назад"]), handle_knowledge_base))
    
    # Обработчики раздела "О нас"
    application.add_handler(MessageHandler(filters.Text([
        "❓ Часто задаваемые вопросы", "💼 Карьера", "📊 Аттестация", 
        "👥 Программа 'Приведи друга'", "🔙 Назад"
    ]), handle_about_menu))
    
    # Обработчики для кнопки "Карьера"
    application.add_handler(MessageHandler(filters.Text(["💼 Карьера"]), show_career_menu))
    
    # Обработчики подменю "Карьера"
    application.add_handler(MessageHandler(filters.Text([
        "📋 Вакансии", "📈 Карьерный рост", "🔙 Назад к 'О нас'"
    ]), handle_career_submenu))
    
    print("Бот запущен...")
    application.run_polling()


if __name__ == "__main__":
    main()