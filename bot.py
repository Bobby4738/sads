import json
import os
import logging
import random
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ConversationHandler,
    filters,
    ContextTypes,
)

from dotenv import load_dotenv
load_dotenv()


# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
TOKEN = os.environ.get ('TOKEN')
AUTHOR_NAME = "Lolik"

# Глобальный словарь для хранения данных пользователей
user_data = {}

# Этапы диалога заполнения профиля
ASK_NAME, ASK_COLOR = range(2)

# Загрузка данных из файла user.json при запуске
def load_data():
    global user_data
    if os.path.exists("user.json"):
        with open("user.json", "r", encoding="utf-8") as f:
            try:
                user_data = json.load(f)
            except json.JSONDecodeError:
                user_data = {}

# Сохранение словаря user_data в файл user.json
def save_data():
    with open("user.json", "w", encoding="utf-8") as f:
        json.dump(user_data, f, ensure_ascii=False, indent=4)

# Списки шуток и реплик
BLACK_JOKES = [
    "Мой дедушка предсказал, что Титаник утонет. Он кричал, предупреждал всех, но его никто не слушал. В итоге его просто выгнали из кинотеатра.",
    "В чём разница между пессимистом и оптимистом? Пессимист видит тёмный тоннель. Оптимист видит свет в конце тоннеля. Реалист видит два огня приближающегося поезда. А машинист видит трёх идиотов на рельсах.",
    "— Доктор, я жить буду?\n— А смысл?",
    "Я не страдаю от безумия. Я им наслаждаюсь каждую минуту.",
    "Если жизнь повернулась к тебе задом — не расстраивайся, возможно, она просто нагнулась за кирпичом.",
    "Лучший способ избежать разочарования — ничего ни от кого не ждать. Особенно от парашюта, который ты складывал сам."
]

CAT_REPLIES = [
    "Знаешь, почему у котов девять жизней? Чтобы восемь раз посмотреть, как ты делаешь глупости, и на девятый отвернуться. 🐈‍⬛",
    "Твоё сообщение настолько бессмысленно, что даже мой воображаемый кот пошёл закапывать его в лоток. 🐾",
    "У кота хотя бы есть лапки и оправдание, почему он целый день ничего не делает. А у тебя какое? 🤡",
    "Если ты умрёшь в одиночестве, кот не будет плакать. Он просто подождёт пару дней, пока проголодается. 💀🐈",
    "Кот смотрит на тебя с презрением. И знаешь что? В этот раз я с ним полностью согласен.",
    "В три часа ночи по твоей комнате пробежит тыгыдык-демон. Считай это рецензией на твои слова. 🐾🔥",
    "Даже шерстяной комок, который кот выплюнул на ковёр, несёт в себе больше глубокого смысла, чем это сообщение."
]

PROPHECIES = [
    "Сегодня твой мизинец непременно встретится с углом тумбочки. Звёзды уже запаслись попкорном. 🔮",
    "В 03:14 ночи невидимый кот пробежит по твоему лицу. Смирись, судьбу не обманешь. 🐈‍⬛",
    "Тебя ждёт неожиданная удача! Правда, не сегодня, не в этом году и, скорее всего, не тебя. 🤡",
    "Сегодня лучше не выходить из дома. Впрочем, дома тебя тоже ничего хорошего не ждёт. 💀",
    "Береги печеньки: сегодня кто-то съест последнюю, и это будешь не ты."
]

CAT_CHARGES = [
    "Обвинение: ты слишком медленно насыпал корм в миску (задержка 4 секунды).\nПриговор: пожизненное игнорирование и взгляд полный презрения. ⚖️🐈‍⬛",
    "Обвинение: ты посмел погладить чужого кота на улице.\nПриговор: налог в виде трёх пакетиков влажного корма. 🐾",
    "Обвинение: дно миски было видно на 2 миллиметра — кот чуть не умер от голода!\nПриговор: ночной тыгыдык по твоей грудной клетке. 💀",
    "Обвинение: ты закрыл дверь в ванную без разрешения пушистого надзирателя.\nПриговор: скрестись в дверь до скончания веков. 🤡"
]
# Клавиатуры
def get_main_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("👤 Профиль", callback_data="profile"),
            InlineKeyboardButton("🤡 О боте", callback_data="about"),
        ],
        [
            InlineKeyboardButton("💀 Шутка", callback_data="joke"),
            InlineKeyboardButton("✍️ Автор", callback_data="author"),
        ],
        [
            InlineKeyboardButton("🐾 Погладить пузо", callback_data="belly"),
            InlineKeyboardButton("🔮 Предсказание", callback_data="prophecy"),
        ],
        [
            InlineKeyboardButton("⚖️ Суд пушистого совета", callback_data="court"),
        ],
        [
            InlineKeyboardButton("💣 Обезвредить хлопушку", callback_data="bomb_start"),
            InlineKeyboardButton("📊 Сканер тлена", callback_data="scanner"),
        ]
    ])

def get_profile_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✏️ Заполнить / Изменить профиль", callback_data="edit_profile")]
    ])

def get_bomb_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("🔴 Красный провод", callback_data="wire_red"),
            InlineKeyboardButton("🔵 Синий провод", callback_data="wire_blue"),
        ]
    ])

# Формирование текста профиля из словаря user_data
def format_profile_text(user_id: str) -> str:
    profile = user_data.get(user_id)
    if profile:
        return (
            f"📁 **ТВОЙ ПРОФИЛЬ (user.json):**\n\n"
            f"• **Имя:** {profile['name']}\n"
            f"• **Любимый цвет:** {profile['color']}\n\n"
            f"Кот проверил твоё досье и презрительно фыркнул. 🐈‍⬛"
        )
    return (
        "📁 **Профиль не найден!**\n"
        "В файле user.json о тебе пока ничего нет. Нажми кнопку ниже, чтобы заполнить. 🤡"
    )

# Обработчик команды /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    first_name = update.effective_user.first_name
    await update.message.reply_text(
        f"Добро пожаловать на тёмную сторону цирка, {first_name}! 🎪💀\n"
        "Проверь свой /profile, жми на кнопки-челленджи или напиши любое слово — я отвечу про котов. 🐈‍⬛",
        reply_markup=get_main_keyboard()
    )

# Обработчик команды /joke
async def send_joke(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"💀 {random.choice(BLACK_JOKES)}")

# Обработчик команды /profile
async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = str(update.effective_user.id)
    text = format_profile_text(user_id)
    await update.message.reply_text(text, parse_mode="Markdown", reply_markup=get_profile_keyboard())

# Начало диалога заполнения профиля
async def start_edit_profile(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    await query.message.reply_text(
        "📝 Начинаем заполнение профиля!\n"
        "Напиши, **как тебя зовут** (или /cancel для отмены):",
        parse_mode="Markdown"
    )
    return ASK_NAME

# Сохранение имени и запрос любимого цвета
async def save_name(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data["temp_name"] = update.message.text.strip()
    await update.message.reply_text(
        f"Записал: **{context.user_data['temp_name']}**.\n"
        "Теперь напиши свой **любимый цвет**:",
        parse_mode="Markdown"
    )
    return ASK_COLOR

# Сохранение цвета в словарь user_data и запись в user.json
async def save_color(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user_id = str(update.effective_user.id)
    user_data[user_id] = {
        "name": context.user_data.get("temp_name", "Аноним"),
        "color": update.message.text.strip()
    }
    save_data()

    await update.message.reply_text(
        "✅ **Профиль сохранён в user.json!**\n\n" + format_profile_text(user_id),
        parse_mode="Markdown",
        reply_markup=get_profile_keyboard()
    )
    return ConversationHandler.END

# Отмена заполнения профиля
async def cancel_edit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("❌ Заполнение профиля отменено. 🤡")
    return ConversationHandler.END

# Обработчик нажатий на остальные inline-кнопки
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == "profile":
        user_id = str(query.from_user.id)
        text = format_profile_text(user_id)
        await query.message.reply_text(text, parse_mode="Markdown", reply_markup=get_profile_keyboard())
    elif query.data == "about":
        await query.message.reply_text(
            "Я клоун, который слишком много видел, травит чёрные шутки и хранит твои данные в user.json. 🤡🐈‍⬛"
        )
    elif query.data == "joke":
        await query.message.reply_text(f"💀 {random.choice(BLACK_JOKES)}")
    elif query.data == "author":
        await query.message.reply_text(f"Меня создал: {AUTHOR_NAME}")
    elif query.data == "belly":
        if random.randint(1, 6) == 1:
            await query.message.reply_text(
                "🩸 КУСЬ! Ловушка захлопнулась! Кот вцепился в руку всеми четырьмя лапами. 🐈‍⬛💀"
            )
        else:
            await query.message.reply_text(
                "🐾 Мур-р-р... На этот раз кот милостиво разрешил погладить пузо и не откусил тебе руку. 🤡"
            )
    elif query.data == "prophecy":
        await query.message.reply_text(f"🔮 Клоун заглянул в хрустальный шар:\n\n{random.choice(PROPHECIES)}")
    elif query.data == "court":
        await query.message.reply_text(f"⚖️ ВЕРХОВНЫЙ СУД КОТОВ ВСТАЛ:\n\n{random.choice(CAT_CHARGES)}")
    elif query.data == "bomb_start":
        await query.message.reply_text(
            "💣 Тик-так! Клоунская хлопушка вот-вот рванёт! Какой провод перережешь?",
            reply_markup=get_bomb_keyboard()
        )
    elif query.data in ("wire_red", "wire_blue"):
        if random.choice([True, False]):
            await query.edit_message_text(
                "🎉 ПШИК! Хлопушка оказалась бракованной, из неё вылетела грустная записка «Ты всё равно проиграл». 🤡"
            )
        else:
            await query.edit_message_text(
                "💥 БАБАХ! Тебя с головы до ног засыпало блёстками и кошачьей шерстью. 💀🐈‍⬛"
            )
    elif query.data == "scanner":
        await query.message.reply_text(
            f"📊 РЕЗУЛЬТАТЫ СКАНИРОВАНИЯ ТЛЕНА:\n"
            f"• Удача на сегодня: {random.randint(0, 100)}%\n"
            f"• Уровень токсичного сарказма: {random.randint(50, 100)}%\n"
            f"• Остаток кошачьих жизней: {random.randint(1, 9)} из 9 🐈‍⬛"
        )

# Реакция про котов на любой случайный текст
async def reply_to_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(random.choice(CAT_REPLIES))

# Главная функция запуска бота
def main() -> None:
    # Загружаем сохранённые профили из user.json при старте
    load_data()

    application = Application.builder().token(TOKEN).build()

    # Диалог заполнения профиля
    profile_conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(start_edit_profile, pattern="^edit_profile$")],
        states={
            ASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_name)],
            ASK_COLOR: [MessageHandler(filters.TEXT & ~filters.COMMAND, save_color)],
        },
        fallbacks=[CommandHandler("cancel", cancel_edit)],
    )

    application.add_handler(profile_conv_handler)
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("joke", send_joke))
    application.add_handler(CommandHandler("profile", profile_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_to_text))

    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
