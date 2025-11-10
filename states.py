from telegram.ext import ConversationHandler

# Состояния для регистрации перед тестом
REGISTER_NAME, REGISTER_PHONE, REGISTER_POSITION, REGISTER_STORE = range(4)

# Состояния для теста
TEST_IN_PROGRESS = 4

MULTIPLE_CHOICE_SELECTION = 5 