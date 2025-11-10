import asyncio
import os
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler
from data import get_random_pgo_questions
from states import REGISTER_NAME, REGISTER_PHONE, REGISTER_POSITION, REGISTER_STORE, TEST_IN_PROGRESS, MULTIPLE_CHOICE_SELECTION
from config import HR_GROUP_CHAT_ID

# Хранилище для данных пользователей во время теста ПГО
pgo_user_sessions = {}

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

async def start_pgo_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начинает процесс тестирования ПГО"""
    user_id = update.effective_user.id
    
    # Инициализируем сессию пользователя
    pgo_user_sessions[user_id] = {
        'fio': None,
        'phone': None,
        'position': None,
        'store': None,
        'questions': get_random_pgo_questions(10),
        'current_question': 0,
        'answers': [],
        'score': 0,
        'chat_type': update.effective_chat.type,
        'selected_answers': []
    }
    
    await update.message.reply_text(
        "📊 Тест ПГО (Продавец гастрономического отдела)\n\n"
        "Тест состоит из 10 случайных вопросов о работе в гастрономическом отделе.\n\n"
        "Перед началом теста необходимо заполнить анкету.\n"
        "Пожалуйста, введите ваше ФИО (полностью):\n\n"
        "❌ Для отмены теста введите /cancel",
        reply_markup=ReplyKeyboardRemove()
    )
    
    return REGISTER_NAME

async def register_name_pgo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает ФИО пользователя для теста ПГО"""
    user_id = update.effective_user.id
    fio = update.message.text
    
    if fio == '/cancel':
        return await cancel_pgo_test(update, context)
    
    if len(fio.split()) < 2:
        await update.message.reply_text(
            "Пожалуйста, введите ФИО полностью (Фамилия Имя Отчество):\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_NAME
    
    pgo_user_sessions[user_id]['fio'] = fio
    
    await update.message.reply_text(
        "Теперь введите ваш номер телефона:\n"
        "Пример: +79123456789 или 89123456789\n\n"
        "❌ Для отмены теста введите /cancel"
    )
    
    return REGISTER_PHONE

async def register_phone_pgo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает номер телефона"""
    user_id = update.effective_user.id
    phone = update.message.text
    
    if phone == '/cancel':
        return await cancel_pgo_test(update, context)
    
    if not any(char.isdigit() for char in phone) or len(phone) < 10:
        await update.message.reply_text(
            "Пожалуйста, введите корректный номер телефона:\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_PHONE
    
    pgo_user_sessions[user_id]['phone'] = phone
    
    await update.message.reply_text(
        "Напишите вашу должность:\n\n"
        "❌ Для отмены теста введите /cancel"
    )
    
    return REGISTER_POSITION

async def register_position_pgo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает должность пользователя"""
    user_id = update.effective_user.id
    position = update.message.text
    
    if position == '/cancel':
        return await cancel_pgo_test(update, context)
    
    if len(position.strip()) < 2:
        await update.message.reply_text(
            "Пожалуйста, введите вашу должность:\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_POSITION
    
    pgo_user_sessions[user_id]['position'] = position
    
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

async def register_store_pgo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получает магазин пользователя и начинает тест"""
    user_id = update.effective_user.id
    store = update.message.text
    
    if store == '/cancel':
        return await cancel_pgo_test(update, context)
    
    if store not in STORES_LIST:
        await update.message.reply_text(
            "Пожалуйста, выберите магазин из предложенного списка:\n\n"
            "❌ Для отмены теста введите /cancel"
        )
        return REGISTER_STORE
    
    pgo_user_sessions[user_id]['store'] = store
    
    await update.message.reply_text(
        f"✅ Регистрация завершена!\n\n"
        f"📋 Ваши данные:\n"
        f"• ФИО: {pgo_user_sessions[user_id]['fio']}\n"
        f"• Телефон: {pgo_user_sessions[user_id]['phone']}\n"
        f"• Должность: {pgo_user_sessions[user_id]['position']}\n"
        f"• Магазин: {pgo_user_sessions[user_id]['store']}\n\n"
        f"Тест ПГО состоит из 10 случайных вопросов.\n\n"
        f"❌ Для отмены теста введите /cancel\n\n"
        f"Начинаем тест!",
        reply_markup=ReplyKeyboardRemove()
    )
    
    await asyncio.sleep(2)
    return await ask_pgo_question(update, context)

async def ask_pgo_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Задает следующий вопрос теста ПГО"""
    user_id = update.effective_user.id
    session = pgo_user_sessions[user_id]
    current_q = session['current_question']
    
    if current_q >= len(session['questions']):
        return await finish_pgo_test(update, context)
    
    question_data = session['questions'][current_q]
    
    # Сбрасываем выбранные ответы для нового вопроса
    session['selected_answers'] = []
    
    # Сначала отправляем картинку, если она есть
    if question_data.get('image'):
        # Пробуем разные пути к картинкам
        possible_paths = [
            os.path.join('handlers', 'images', question_data['image']),
            os.path.join('images', question_data['image']),
            os.path.join('handlers', 'image', question_data['image']),
            question_data['image']
        ]
        
        image_sent = False
        for image_path in possible_paths:
            if os.path.exists(image_path):
                try:
                    with open(image_path, 'rb') as photo:
                        await update.message.reply_photo(
                            photo=photo, 
                            caption=f"Вопрос {current_q + 1}/10:\n\n{question_data['question']}"
                        )
                        image_sent = True
                        break
                except Exception as e:
                    print(f"Ошибка отправки изображения {image_path}: {e}")
                    continue
        
        if not image_sent:
            await update.message.reply_text(
                f"Вопрос {current_q + 1}/10:\n\n{question_data['question']}\n\n"
                f"📎 Изображение: {question_data['image']} (файл не найден)\n\n"
            )
    else:
        await update.message.reply_text(
            f"Вопрос {current_q + 1}/10:\n\n{question_data['question']}\n\n"
        )
    
    # Определяем тип вопроса
    is_multiple_choice = isinstance(question_data['correct_answer'], list)
    
    # Формируем текст с инструкциями
    instruction_text = ""
    if is_multiple_choice:
        instruction_text = (
            "🔸 Выберите ВСЕ правильные варианты\n"
            "📝 Нажимайте на номера ответов для выбора/отмены\n"
            "✅ Нажмите 'Готово' когда закончите выбор\n\n"
        )
    else:
        instruction_text = "🔸 Выберите ОДИН правильный вариант\n\n"
    
    instruction_text += "Варианты ответов:\n"
    
    await update.message.reply_text(instruction_text)
    
    # Создаем клавиатуру с вариантами ответов
    keyboard = create_options_keyboard(question_data, session, is_multiple_choice)
    
    await update.message.reply_text(
        "Выберите вариант ответа:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    return MULTIPLE_CHOICE_SELECTION if is_multiple_choice else TEST_IN_PROGRESS

def create_options_keyboard(question_data, session, is_multiple_choice):
    """Создает клавиатуру с вариантами ответов"""
    keyboard = []
    options_per_row = 2
    
    for i in range(0, len(question_data['options']), options_per_row):
        row = []
        for j in range(options_per_row):
            if i + j < len(question_data['options']):
                option_num = i + j + 1
                option_text = question_data['options'][i + j]
                if is_multiple_choice and (i + j) in session.get('selected_answers', []):
                    row.append(f"✓ {option_num}. {option_text}")
                else:
                    row.append(f"{option_num}. {option_text}")
        if row:
            keyboard.append(row)
    
    if is_multiple_choice:
        keyboard.append(["✅ Готово"])
    
    keyboard.append(["❌ Отмена теста"])
    
    return keyboard

async def handle_answer_pgo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает ответ пользователя в тесте ПГО"""
    user_id = update.effective_user.id
    session = pgo_user_sessions[user_id]
    current_q = session['current_question']
    question_data = session['questions'][current_q]
    
    user_answer = update.message.text
    
    if user_answer == '/cancel' or user_answer == '❌ Отмена теста':
        return await cancel_pgo_test(update, context)
    
    is_multiple_choice = isinstance(question_data['correct_answer'], list)
    
    if is_multiple_choice:
        if user_answer == '✅ Готово':
            if not session['selected_answers']:
                await update.message.reply_text(
                    "❌ Вы не выбрали ни одного варианта. Пожалуйста, выберите хотя бы один вариант.",
                    reply_markup=ReplyKeyboardRemove()
                )
                await asyncio.sleep(1)
                return await ask_pgo_question(update, context)
            
            return await process_multiple_choice_answer_pgo(update, context)
        
        else:
            try:
                clean_answer = user_answer.lstrip('✓ ').strip()
                answer_num = int(clean_answer[0]) - 1
                
                if 0 <= answer_num < len(question_data['options']):
                    if answer_num in session['selected_answers']:
                        session['selected_answers'].remove(answer_num)
                        message = f"❌ Вариант {answer_num + 1} убран из выбора"
                    else:
                        session['selected_answers'].append(answer_num)
                        message = f"✅ Вариант {answer_num + 1} добавлен в выбор"
                    
                    if session['selected_answers']:
                        selected_text = ", ".join([str(num + 1) for num in sorted(session['selected_answers'])])
                        message += f"\n\n📋 Текущий выбор: {selected_text}"
                    
                    keyboard = create_options_keyboard(question_data, session, is_multiple_choice)
                    
                    await update.message.reply_text(
                        message,
                        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                    )
                    
                    return MULTIPLE_CHOICE_SELECTION
                else:
                    raise ValueError("Некорректный номер варианта")
                    
            except (ValueError, IndexError):
                await update.message.reply_text(
                    "❌ Пожалуйста, выберите вариант из предложенных или нажмите '✅ Готово'",
                    reply_markup=ReplyKeyboardRemove()
                )
                await asyncio.sleep(1)
                return await ask_pgo_question(update, context)
    
    else:
        try:
            answer_num = int(user_answer[0]) - 1
            if answer_num < 0 or answer_num >= len(question_data['options']):
                raise ValueError
            
            session['answers'].append({
                'question': question_data['question'],
                'user_answer': user_answer,
                'correct_answer': question_data['correct_answer'],
                'is_correct': answer_num == question_data['correct_answer']
            })
            
            if answer_num == question_data['correct_answer']:
                session['score'] += 1
            
            correct_option = question_data['options'][question_data['correct_answer']]
            result_text = (
                f"✅ Правильный ответ: {correct_option}\n\n"
                f"Ваш ответ: {user_answer}\n"
                f"Результат: {'✅ Верно' if answer_num == question_data['correct_answer'] else '❌ Неверно'}\n\n"
                f"Переходим к следующему вопросу..."
            )
            
            await update.message.reply_text(result_text, reply_markup=ReplyKeyboardRemove())
            await asyncio.sleep(3)
            
            session['current_question'] += 1
            
            return await ask_pgo_question(update, context)
            
        except (ValueError, IndexError):
            await update.message.reply_text(
                "❌ Пожалуйста, выберите ответ из предложенных вариантов",
                reply_markup=ReplyKeyboardRemove()
            )
            await asyncio.sleep(1)
            return await ask_pgo_question(update, context)

async def process_multiple_choice_answer_pgo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает завершение выбора в вопросах с множественным выбором"""
    user_id = update.effective_user.id
    session = pgo_user_sessions[user_id]
    current_q = session['current_question']
    question_data = session['questions'][current_q]
    
    selected_answers = sorted(session['selected_answers'])
    correct_answer = sorted(question_data['correct_answer'])
    
    is_correct = selected_answers == correct_answer
    
    selected_text = ", ".join([str(num + 1) for num in selected_answers])
    correct_text = ", ".join([str(num + 1) for num in correct_answer])
    
    session['answers'].append({
        'question': question_data['question'],
        'user_answer': selected_text,
        'correct_answer': correct_text,
        'is_correct': is_correct
    })
    
    if is_correct:
        session['score'] += 1
    
    result_text = (
        f"✅ Правильные ответы: {correct_text}\n\n"
        f"Ваш ответ: {selected_text}\n"
        f"Результат: {'✅ Верно' if is_correct else '❌ Неверно'}\n\n"
        f"Переходим к следующему вопросу..."
    )
    
    await update.message.reply_text(result_text, reply_markup=ReplyKeyboardRemove())
    await asyncio.sleep(3)
    
    session['current_question'] += 1
    
    return await ask_pgo_question(update, context)

async def finish_pgo_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Завершает тест ПГО и отправляет результаты"""
    user_id = update.effective_user.id
    session = pgo_user_sessions[user_id]
    
    score = session['score']
    total_questions = len(session['questions'])
    percentage = (score / total_questions) * 100
    
    result_text = (
        f"🎉 Тест ПГО завершен!\n\n"
        f"Результаты:\n"
        f"Правильных ответов: {score}/{total_questions}\n"
        f"Успешность: {percentage:.1f}%\n\n"
    )
    
    if percentage >= 80:
        result_text += "Отличный результат! 🏆\nВы демонстрируете высокий уровень подготовки для работы в гастрономическом отделе."
    elif percentage >= 60:
        result_text += "Хороший результат! 👍\nВы имеете хорошие шансы на позицию продавца."
    elif percentage >= 40:
        result_text += "Удовлетворительный результат. 📊\nРекомендуется дополнительное обучение."
    else:
        result_text += "Требуется дополнительная подготовка. 📚\nРекомендуем изучить материалы о работе в гастрономии."
    
    await update.message.reply_text(result_text)
    
    await send_pgo_results_to_hr_group(update, context, session)
    
    if user_id in pgo_user_sessions:
        del pgo_user_sessions[user_id]
    
    from handlers.start import start_command
    await start_command(update, context)
    
    return ConversationHandler.END

async def send_pgo_results_to_hr_group(update: Update, context: ContextTypes.DEFAULT_TYPE, session):
    """Отправляет результаты теста ПГО в группу HR"""
    try:
        results_text = (
            f"📊 Новые результаты теста ПГО\n\n"
            f"👤 Кандидат: {session['fio']}\n"
            f"📞 Телефон: {session['phone']}\n"
            f"💼 Должность: {session['position']}\n"
            f"🏪 Магазин: {session['store']}\n"
            f"🔗 Telegram: @{update.effective_user.username if update.effective_user.username else 'Не указан'}\n"
            f"🆔 User ID: {update.effective_user.id}\n\n"
            f"📈 Результат: {session['score']}/10 ({session['score']/10*100:.1f}%)\n\n"
            f"📋 Детальные ответы:\n"
        )
        
        for i, answer in enumerate(session['answers'], 1):
            results_text += f"\n{i}. {answer['question']}\n"
            results_text += f"   👤 Ответ: {answer['user_answer']}\n"
            results_text += f"   ✅ Правильные ответы: {answer['correct_answer']}\n"
            results_text += f"   📊 Результат: {'✅ Верно' if answer['is_correct'] else '❌ Неверно'}\n"
        
        await context.bot.send_message(chat_id=HR_GROUP_CHAT_ID, text=results_text)
        
        await update.message.reply_text("✅ Ваши результаты отправлены HR-менеджерам. Мы свяжемся с вами в ближайшее время!")
        
    except Exception as e:
        print(f"Ошибка отправки результатов теста ПГО в группу HR: {e}")
        await update.message.reply_text("❌ Результаты сохранены, но возникла ошибка при отправке HR-менеджерам.")

async def cancel_pgo_test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отменяет тест ПГО"""
    user_id = update.effective_user.id
    
    user_data = pgo_user_sessions.get(user_id, {})
    fio = user_data.get('fio', 'не указано')
    phone = user_data.get('phone', 'не указан')
    position = user_data.get('position', 'не указана')
    store = user_data.get('store', 'не указан')
    
    if user_id in pgo_user_sessions:
        del pgo_user_sessions[user_id]
    
    cancel_text = (
        "❌ Тест ПГО отменен.\n\n"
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