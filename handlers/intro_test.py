import asyncio
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler
from data import get_random_intro_questions
from states import REGISTER_NAME, REGISTER_PHONE, REGISTER_POSITION, REGISTER_STORE, TEST_IN_PROGRESS
from config import HR_GROUP_CHAT_ID

# Хранилище для данных пользователей во время вводного теста
intro_user_sessions = {}

# Список магазинов для выбора
STORES_LIST = [
    "Б01 (ул.Никитина, 114)",
    "Б02 (ул. Островского, 200)",
    "Б03 (ул. Пермитина, 24)",
    "Б07 (ул. Степная, 25Б)",
    "Б08 (ул. Тюменская, 2)",
    "Б09 (ул. Линейная, 114/3)",
    "Б10 (пл. Карла Маркса, 3)",
    "Б11 (ул. Немировича Данченко, 145/2)",
    "Б12 (ул. Ленина, 6/1)",
    "Б13 (ул. Ленинградская, 19А)",
    "Б14 (ул. Инженерная, 5/1)",
    "Б15 (ул. Первомайская, 57)",
    "Б32 (ул. Васильева, 59/2)",
    "Б33 (ул. Гущина, 154 В)",
    "Б34 (ул. Мухачёва, 200)",
    "Б42 (пр-кт Ленина, 217)",
    "Б44 (ул. 79 Гвардейской Дивизии, 13А)",
    "Б48 (ул. Беринга, 9)",
    "Б49 (ул. Елизаровых, 53А)",
    "Б50 (ул. Лазарева, 6В)",
    "Б51 (ул. Пастера, 2В)",
    "Б52 (пр-кт Мира, 48/3)",
    "Б53 (п. Зональная Станция, ул. Солнечная, 19/1)",
    "ДК Станционная",
    "ДК Айвазовского"
]

async def start_intro_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начинает процесс вводного тестирования"""
    user_id = update.effective_user.id
    
    # Инициализируем сессию пользователя
    intro_user_sessions[user_id] = {
        'fio': None,
        'phone': None,
        'position': None,
        'store': None,
        'questions': get_random_intro_questions(10),
        'current_question': 0,
        'answers': [],
        'score': 0,
        'chat_type': update.effective_chat.type
    }
    
    await update.message.reply_text(
        "🧾 Вводный тест\n\n"
        "Перед началом теста необходимо заполнить анкету.\n"
        "Пожалуйста, введите ваше ФИО (полностью):\n\n"
        "❌ Для отмены теста введите /cancel",
        reply_markup=ReplyKeyboardRemove()
    )
    
    return REGISTER_NAME

async def register_name_intro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает ФИО пользователя для вводного теста"""
    user_id = update.effective_user.id
    fio = update.message.text
    
    if fio == '/cancel':
        return await cancel_intro_test(update, context)
    
    if len(fio.split()) < 2:
        await update.message.reply_text(
            "Пожалуйста, введите ФИО полностью (Фамилия Имя Отчество):\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_NAME
    
    intro_user_sessions[user_id]['fio'] = fio
    
    await update.message.reply_text(
        "Теперь введите ваш номер телефона:\n"
        "Пример: +79123456789 или 89123456789\n\n"
        "❌ Для отмены теста введите /cancel"
    )
    
    return REGISTER_PHONE

async def register_phone_intro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает номер телефона"""
    user_id = update.effective_user.id
    phone = update.message.text
    
    if phone == '/cancel':
        return await cancel_intro_test(update, context)
    
    if not any(char.isdigit() for char in phone) or len(phone) < 10:
        await update.message.reply_text(
            "Пожалуйста, введите корректный номер телефона:\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_PHONE
    
    intro_user_sessions[user_id]['phone'] = phone
    
    await update.message.reply_text(
        "Напишите вашу должность:\n\n"
        "❌ Для отмены теста введите /cancel"
    )
    
    return REGISTER_POSITION

async def register_position_intro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает должность пользователя"""
    user_id = update.effective_user.id
    position = update.message.text
    
    if position == '/cancel':
        return await cancel_intro_test(update, context)
    
    if len(position.strip()) < 2:
        await update.message.reply_text(
            "Пожалуйста, введите вашу должность:\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_POSITION
    
    intro_user_sessions[user_id]['position'] = position
    
    # Создаем клавиатуру с магазинами
    store_keyboard = []
    for store in STORES_LIST:
        store_keyboard.append([store])
    
    await update.message.reply_text(
        "Выберите номер вашего магазина:\n\n"
        "❌ Для отмены теста введите /cancel",
        reply_markup=ReplyKeyboardMarkup(store_keyboard, resize_keyboard=True)
    )
    
    return REGISTER_STORE

async def register_store_intro(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает магазин пользователя и начинает тест"""
    user_id = update.effective_user.id
    store = update.message.text
    
    if store == '/cancel':
        return await cancel_intro_test(update, context)
    
    # Проверяем, что выбран существующий магазин
    if store not in STORES_LIST:
        await update.message.reply_text(
            "Пожалуйста, выберите магазин из предложенного списка:\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_STORE
    
    intro_user_sessions[user_id]['store'] = store
    
    await update.message.reply_text(
        f"✅ Регистрация завершена!\n\n"
        f"📋 Ваши данные:\n"
        f"• ФИО: {intro_user_sessions[user_id]['fio']}\n"
        f"• Телефон: {intro_user_sessions[user_id]['phone']}\n"
        f"• Должность: {intro_user_sessions[user_id]['position']}\n"
        f"• Магазин: {intro_user_sessions[user_id]['store']}\n\n"
        f"Вводный тест состоит из {len(intro_user_sessions[user_id]['questions'])} случайных вопросов.\n\n"
        f"❌ Для отмены теста введите /cancel\n\n"
        f"Начинаем тест!",
        reply_markup=ReplyKeyboardRemove()
    )
    
    await asyncio.sleep(2)
    return await ask_intro_question(update, context)

async def ask_intro_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Задает следующий вопрос вводного теста"""
    user_id = update.effective_user.id
    session = intro_user_sessions[user_id]
    current_q = session['current_question']
    
    if current_q >= len(session['questions']):
        return await finish_intro_test(update, context)
    
    question_data = session['questions'][current_q]
    
    if question_data['type'] == 'text_input':
        # Вопрос с текстовым ответом
        question_text = (
            f"Вопрос {current_q + 1}/{len(session['questions'])}:\n\n"
            f"{question_data['question']}\n\n"
            f"💬 Введите ваш ответ текстом:\n\n"
            f"❌ Для отмены теста введите /cancel"
        )
        await update.message.reply_text(question_text, reply_markup=ReplyKeyboardRemove())
        
    else:
        # Вопрос с вариантами ответов
        keyboard = []
        for i, option in enumerate(question_data['options']):
            keyboard.append([f"{i+1}. {option}"])
        
        question_text = (
            f"Вопрос {current_q + 1}/{len(session['questions'])}:\n\n"
            f"{question_data['question']}\n\n"
            f"Варианты ответов:\n\n"
            f"❌ Для отмены теста введите /cancel"
        )
        
        await update.message.reply_text(question_text, reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    
    return TEST_IN_PROGRESS

async def handle_intro_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает ответ пользователя в вводном тесте"""
    user_id = update.effective_user.id
    session = intro_user_sessions[user_id]
    current_q = session['current_question']
    question_data = session['questions'][current_q]
    
    user_answer = update.message.text
    
    if user_answer == '/cancel':
        return await cancel_intro_test(update, context)
    
    # Проверяем правильность ответа для вопросов с вариантами
    is_correct = None
    if question_data['type'] == 'multiple_choice':
        try:
            # Извлекаем номер ответа
            answer_num = int(user_answer[0]) - 1
            
            # ОСОБАЯ ПРОВЕРКА ДЛЯ ВОПРОСА "НОМЕР МАГАЗИНА"
            if question_data['question'] == "Номер магазина":
                # Для вопроса "Номер магазина" любой ответ считается правильным
                is_correct = True
            elif isinstance(question_data['correct_answer'], list):
                # Несколько правильных ответов
                is_correct = answer_num in question_data['correct_answer']
            else:
                # Один правильный ответ
                is_correct = answer_num == question_data['correct_answer']
        except (ValueError, IndexError):
            is_correct = False
    
    # Сохраняем ответ пользователя
    session['answers'].append({
        'question': question_data['question'],
        'user_answer': user_answer,
        'type': question_data['type'],
        'is_correct': is_correct
    })
    
    # Начисляем баллы за правильные ответы
    if is_correct:
        session['score'] += 1
    
    # Показываем результат для вопросов с вариантами
    if question_data['type'] == 'multiple_choice':
        # ОСОБЫЙ СЛУЧАЙ ДЛЯ ВОПРОСА "НОМЕР МАГАЗИНА"
        if question_data['question'] == "Номер магазина":
            result_text = (
                f"✅ Ответ принят!\n\n"
                f"Ваш ответ: {user_answer}\n"
                f"Результат: ✅ Верно\n\n"
                f"Переходим к следующему вопросу..."
            )
        elif isinstance(question_data['correct_answer'], list):
            correct_answers = ", ".join([str(i+1) for i in question_data['correct_answer']])
            result_text = f"📊 Правильные ответы: {correct_answers}"
            result_text += f"\nВаш ответ: {user_answer}"
            result_text += f"\nРезультат: {'✅ Верно' if is_correct else '❌ Неверно'}\n\n"
            result_text += "Переходим к следующему вопросу..."
        else:
            correct_answer = question_data['options'][question_data['correct_answer']]
            result_text = f"✅ Правильный ответ: {correct_answer}"
            result_text += f"\nВаш ответ: {user_answer}"
            result_text += f"\nРезультат: {'✅ Верно' if is_correct else '❌ Неверно'}\n\n"
            result_text += "Переходим к следующему вопросу..."
        
        await update.message.reply_text(result_text, reply_markup=ReplyKeyboardRemove())
        await asyncio.sleep(3)
    else:
        # Для текстовых вопросов просто переходим дальше
        await update.message.reply_text(
            "✅ Ответ сохранен!\n\nПереходим к следующему вопросу...",
            reply_markup=ReplyKeyboardRemove()
        )
        await asyncio.sleep(2)
    
    # Переходим к следующему вопросу
    session['current_question'] += 1
    
    return await ask_intro_question(update, context)

async def finish_intro_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Завершает вводный тест и отправляет результаты"""
    user_id = update.effective_user.id
    session = intro_user_sessions[user_id]
    
    # Подсчитываем результаты только для вопросов с вариантами
    multiple_choice_questions = [q for q in session['questions'] if q['type'] == 'multiple_choice']
    total_multiple_choice = len(multiple_choice_questions)
    score_multiple_choice = session['score']
    
    if total_multiple_choice > 0:
        percentage = (score_multiple_choice / total_multiple_choice) * 100
        result_text = (
            f"🎉 Вводный тест завершен!\n\n"
            f"Результаты по тестовым вопросам:\n"
            f"Правильных ответов: {score_multiple_choice}/{total_multiple_choice}\n"
            f"Успешность: {percentage:.1f}%\n\n"
        )
        
        if percentage >= 80:
            result_text += "Отличный результат! 🏆"
        elif percentage >= 60:
            result_text += "Хороший результат! 👍"
        elif percentage >= 40:
            result_text += "Удовлетворительный результат. 📊"
        else:
            result_text += "Рекомендуется дополнительное обучение. 📚"
    else:
        result_text = (
            f"🎉 Вводный тест завершен!\n\n"
            f"Спасибо за прохождение теста!\n\n"
            f"Ваши ответы сохранены и отправлены HR-менеджерам."
        )
    
    await update.message.reply_text(result_text)
    
    # Отправляем результаты в группу HR
    await send_intro_results_to_hr_group(update, context, session)
    
    # Очищаем сессию
    if user_id in intro_user_sessions:
        del intro_user_sessions[user_id]
    
    # Возвращаем в главное меню
    from handlers.start import start_command
    await start_command(update, context)
    
    return ConversationHandler.END

async def send_intro_results_to_hr_group(update: Update, context: ContextTypes.DEFAULT_TYPE, session):
    """Отправляет результаты вводного теста в группу HR"""
    try:
        # Подсчитываем результаты для вопросов с вариантами
        multiple_choice_questions = [q for q in session['questions'] if q['type'] == 'multiple_choice']
        total_multiple_choice = len(multiple_choice_questions)
        score_multiple_choice = session['score']
        
        results_text = (
            f"📊 Новые результаты вводного теста\n\n"
            f"👤 Кандидат: {session['fio']}\n"
            f"📞 Телефон: {session['phone']}\n"
            f"💼 Должность: {session['position']}\n"
            f"🏪 Магазин: {session['store']}\n"
            f"🔗 Telegram: @{update.effective_user.username if update.effective_user.username else 'Не указан'}\n"
            f"🆔 User ID: {update.effective_user.id}\n\n"
        )
        
        if total_multiple_choice > 0:
            percentage = (score_multiple_choice / total_multiple_choice) * 100
            results_text += f"📈 Результат: {score_multiple_choice}/{total_multiple_choice} ({percentage:.1f}%)\n\n"
        
        results_text += f"📋 Ответы на вопросы:\n"
        
        # Добавляем детали по каждому вопросу
        for i, answer in enumerate(session['answers'], 1):
            results_text += f"\n{i}. {answer['question']}\n"
            results_text += f"   👤 Ответ: {answer['user_answer']}\n"
            if answer['type'] == 'multiple_choice' and answer['is_correct'] is not None:
                # ОСОБЫЙ СЛУЧАЙ ДЛЯ ВОПРОСА "НОМЕР МАГАЗИНА"
                if answer['question'] == "Номер магазина":
                    results_text += f"   📊 Результат: ✅ Верно (любой номер магазина принимается)\n"
                else:
                    results_text += f"   📊 Результат: {'✅ Верно' if answer['is_correct'] else '❌ Неверно'}\n"
        
        # Отправляем в группу HR
        await context.bot.send_message(chat_id=HR_GROUP_CHAT_ID, text=results_text)
        
        # Подтверждаем кандидату об отправке
        await update.message.reply_text("✅ Ваши результаты отправлены HR-менеджерам. Мы свяжемся с вами в ближайшее время!")
        
    except Exception as e:
        print(f"Ошибка отправки результатов вводного теста в группу HR: {e}")
        await update.message.reply_text("❌ Результаты сохранены, но возникла ошибка при отправке HR-менеджерам.")

async def cancel_intro_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отменяет вводный тест"""
    user_id = update.effective_user.id
    
    user_data = intro_user_sessions.get(user_id, {})
    fio = user_data.get('fio', 'не указано')
    phone = user_data.get('phone', 'не указан')
    position = user_data.get('position', 'не указана')
    store = user_data.get('store', 'не указан')
    
    if user_id in intro_user_sessions:
        del intro_user_sessions[user_id]
    
    cancel_text = (
        "❌ Вводный тест отменен.\n\n"
        f"Введенные данные:\n"
        f"• ФИО: {fio}\n"
        f"• Телефон: {phone}\n"
        f"• Должность: {position}\n"
        f"• Магазин: {store}\n\n"
        f"Вы можете начать тест заново в любое время."
    )
    
    await update.message.reply_text(cancel_text, reply_markup=ReplyKeyboardRemove())
    
    from handlers.start import start_command
    await start_command(update, context)
    
    return ConversationHandler.END