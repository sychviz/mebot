import json
import logging
import os
import random
from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    Update,
)
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

# Включаем логирование, чтобы видеть ошибки в консоли
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# Вставьте сюда ваш токен от @BotFather
from dotenv import load_dotenv
import os
load_dotenv()
TOKEN = os.getenv("TOKEN") 
DATA_FILE = "user.json"

# Определяем этапы (состояния) заполнения анкеты
NAME, GAME, SERIES, PROVERB, MINECRAFT_ITEM = range(5)


# Функции для загрузки и сохранения данных в JSON
def load_user_data() -> dict:
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                return {}
    return {}


def save_user_data(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)


# Загружаем существующие профили при запуске скрипта
user_data = load_user_data()

# Список фактов про Майнкрафт
MINECRAFT_FACTS = [
    "Крипер появился из-за ошибки в коде при создании модели свиньи.",
    "Эндермены говорят на английском языке, но задом наперед и с искажением.",
    "Гасты озвучены спящим котом музыкального продюсера C418.",
    "В Майнкрафте есть редкий шанс (1 к 10 000), что в главном меню вместо 'Minecraft' напишется 'Minceraft'.",
    "Алмазная руда встречается реже, чем изумрудная (в горах), но изумруды генерируются только по одному блоку.",
    "Снежные големы оставляют за собой след из снега, но умирают в жарких биомах и под дождем.",
    "Если назвать овцу 'jeb_' с помощью бирки, её шерсть начнет переливаться всеми цветами радуги.",
    "В Краю (The End) нельзя спать — кровать взорвется с силой больше, чем у динамита.",
    "Спруты в ранних версиях игры могли летать и доиться как коровы.",
]


# Функция для превращения обычного текста в "каваии" стиль
def make_kawaii(text: str) -> str:
    prefixes = [
        "(ﾉ◕ヮ◕)ﾉ*:･ﾟ✧ ",
        "UwU ",
        "OwO ",
        "(づ｡◕‿‿◕｡)づ ",
        "☆*:.｡.o(≧▽≦)o.｡.:*☆ ",
    ]
    suffixes = [" ~nya", " (⁄ ⁄>⁄ ▽ ⁄<⁄ ⁄)", " ♡", " ✨", " (｡♥‿♥｡)"]
    cute_text = text.replace("р", "в").replace("Р", "В")
    return f"{random.choice(prefixes)}{cute_text}{random.choice(suffixes)}"


# Возвращает стандартную нижнюю клавиатуру
def get_main_reply_keyboard() -> ReplyKeyboardMarkup:
    reply_keyboard = [
        ["(*^▽^*) Факт о Майнкрафте", "(✿◡‿◡) Каваии привет"],
        ["📝 Заполнить профиль", "👤 Мой профиль"],
        ["(. ❛ ᴗ ❛.) Помощь"],
    ]
    return ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)


# Команда /start
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [
            InlineKeyboardButton("( •̀ ω •́ )y Старт", callback_data="btn_start"),
            InlineKeyboardButton("(. ❛ ᴗ ❛.) Помощь", callback_data="btn_help"),
        ],
        [
            InlineKeyboardButton("(✿◡‿◡) Kawaii", callback_data="btn_kawaii"),
        ],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "ПРИВЕТ МЕНЯ ЗОВУТ РУНЕКヾ(≧ ▽ ≦)ゝ", reply_markup=reply_markup
    )

    await update.message.reply_text(
        "Или используй нижнее меню:", reply_markup=get_main_reply_keyboard()
    )


# Команда /help
async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "Вот что я умею на данный момент:\n\n"
        "🔹 /start — Поприветствовать меня\n"
        "🔹 /setprofile — Заполнить анкету профиля\n"
        "🔹 /profile — Посмотреть сохранённый профиль\n"
        "🔹 /cancel — Отменить заполнение анкеты\n"
        "🔹 /help — Показать этот список команд\n"
        "🔹 /kawaii [текст] — Превратить твой текст в каваии-стиль\n"
        "🔹 Напиши мне любое обычное сообщение — и я расскажу 3 случайных факта про Майнкрафт!"
    )
    await update.message.reply_text(help_text)


# Команда /kawaii
async def kawaii_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "Напиши текст после команды! Например:\n`/kawaii Привет как дела`",
            parse_mode="Markdown",
        )
        return

    original_text = " ".join(context.args)
    await update.message.reply_text(make_kawaii(original_text))


# БЛОК АНКЕТИРОВАНИЯ (ConversationHandler)
async def start_profile_setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Давай заполним твой профиль! (Для отмены напиши /cancel)\n\n"
        "1️⃣ Как тебя зовут?",
        reply_markup=ReplyKeyboardRemove(),
    )
    return NAME


async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    await update.message.reply_text("2️⃣ Какая твоя любимая игра?")
    return GAME


async def get_game(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["game"] = update.message.text
    await update.message.reply_text("3️⃣ Какой твой любимый сериал?")
    return SERIES


async def get_series(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["series"] = update.message.text
    await update.message.reply_text("4️⃣ Напиши свою любимую пословицу:")
    return PROVERB


async def get_proverb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["proverb"] = update.message.text
    await update.message.reply_text(
        "5️⃣ И последнее: какой твой любимый предмет из Майнкрафта?"
    )
    return MINECRAFT_ITEM


async def get_minecraft_item(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    user_data[user_id] = {
        "name": context.user_data["name"],
        "game": context.user_data["game"],
        "series": context.user_data["series"],
        "proverb": context.user_data["proverb"],
        "minecraft_item": update.message.text,
    }

    save_user_data(user_data)

    await update.message.reply_text(
        "✨ Профиль успешно сохранён! Посмотреть его можно командой /profile.",
        reply_markup=get_main_reply_keyboard(),
    )
    return ConversationHandler.END


async def cancel_profile_setup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Заполнение профиля отменено (。>︿<)_θ",
        reply_markup=get_main_reply_keyboard(),
    )
    return ConversationHandler.END


# Команда /profile для просмотра сохранённых данных
async def profile_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in user_data:
        await update.message.reply_text(
            "У тебя пока нет профиля! Нажми «📝 Заполнить профиль» или введи /setprofile."
        )
        return

    profile = user_data[user_id]
    text = (
        "📋 **Твой профиль:**\n\n"
        f"👤 **Имя:** {profile['name']}\n"
        f"🎮 **Любимая игра:** {profile['game']}\n"
        f"📺 **Любимый сериал:** {profile['series']}\n"
        f"📜 **Любимая пословица:** {profile['proverb']}\n"
        f"⛏️ **Любимый предмет в Minecraft:** {profile['minecraft_item']}"
    )
    await update.message.reply_text(text, parse_mode="Markdown")


# Обработка Inline-кнопок
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "btn_start":
        await query.message.reply_text(
            "Мы уже начали! Напиши любое сообщение, чтобы узнать факты о Майнкрафте 🎮"
        )
    elif query.data == "btn_help":
        await query.message.reply_text(
            "Справка: пиши /kawaii [текст] или любое сообщение для фактов о Майнкрафте!"
        )
    elif query.data == "btn_kawaii":
        await query.message.reply_text(make_kawaii("ахаешечки даттебаешечки>_<"))
    else:
        await query.message.reply_text("Неизвестная кнопка (。>︿<)_θ")


# Обработка обычных сообщений и нажатий на нижние Reply-кнопки
async def handle_regular_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text

    if user_text == "(✿◡‿◡) Каваии привет":
        await update.message.reply_text(make_kawaii("ахаешечки даттебаешечки>_<"))
    elif user_text == "(. ❛ ᴗ ❛.) Помощь":
        await help_command(update, context)
    elif user_text == "👤 Мой профиль":
        await profile_command(update, context)
    else:
        facts = random.sample(MINECRAFT_FACTS, 3)
        response = (
            "Вот 3 факта про Майнкрафт для тебя:\n\n"
            f"1️⃣ {facts}\n\n"
            f"2️⃣ {facts}\n\n"
            f"3️⃣ {facts}"
        )
        await update.message.reply_text(response)


# Обработка неизвестных команд
async def unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Я не знаю такую команду (。>︿<)_θ Нажми /help, чтобы посмотреть список!"
    )


def main():
    app = Application.builder().token(TOKEN).build()

    profile_conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("setprofile", start_profile_setup),
            MessageHandler(
                filters.Regex("^📝 Заполнить профиль$"), start_profile_setup
            ),
        ],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            GAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_game)],
            SERIES: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_series)],
            PROVERB: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_proverb)],
            MINECRAFT_ITEM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, get_minecraft_item)
            ],
        },
        fallbacks=[CommandHandler("cancel", cancel_profile_setup)],
    )

    app.add_handler(profile_conv_handler)
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("kawaii", kawaii_command))
    app.add_handler(CommandHandler("profile", profile_command))
    app.add_handler(CallbackQueryHandler(button_callback))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_regular_message)
    )
    app.add_handler(MessageHandler(filters.COMMAND, unknown_command))

    print("Бот Рунек успешно запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
