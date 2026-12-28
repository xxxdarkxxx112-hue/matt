
import os
import re
import datetime
import lolka

TOKEN = os.getenv("LOLKA_TOKEN")

# Начальный словарь. Его можно расширять.
BAD_WORDS = [
    # Русский
    "блядь", "блять", "сука", "хуй", "пизда",
    "пиздец", "ебать", "еблан", "мудак",
    "долбоеб", "нахуй", "похуй", "заебал",
    "выеб", "гандон", "мразь", "сука",

    # Английский
    "fuck", "fucking", "shit", "bitch",
    "asshole", "motherfucker", "dick",
    "bastard", "cunt", "bullshit",

    # Испанский
    "mierda", "puta", "puto", "joder",

    # Немецкий
    "scheisse", "arschloch", "ficken"
]

# Замена некоторых символов
TRANSLATE = str.maketrans({
    "ё": "е",
    "0": "о",
    "3": "з",
    "4": "ч",
    "6": "б",
    "1": "и",
    "а": "a",
    "е": "e",
    "о": "o",
    "р": "p",
    "с": "c",
    "х": "x",
    "у": "y"
})

def normalize(text):
    text = text.lower().translate(TRANSLATE)
    return re.sub(r"[^a-zа-я]", "", text)

def has_bad_word(text):
    normalized = normalize(text)

    for word in BAD_WORDS:
        if word in normalized:
            return True

    return False


class AntiMatBot(lolka.Client):

    async def on_ready(self):
        print(f"Анти-мат бот запущен: {self.user}")

    async def on_message(self, message):

        if message.author.bot:
            return

        # Не проверяем личные сообщения
        if message.guild is None:
            return

        if not has_bad_word(message.content):
            return

        # Удаляем сообщение
        try:
            await message.delete()
        except Exception as error:
            print("Не удалось удалить сообщение:", error)

        # Выдаём тайм-аут на 60 секунд
        try:
            await message.author.timeout(
                datetime.timedelta(seconds=60),
                reason="Запрещённая лексика"
            )

            await message.channel.send(
                f"{message.author.mention}, мат запрещён! "
                "Ты не можешь писать 60 секунд."
            )

        except Exception as error:
            print("Не удалось выдать тайм-аут:", error)


if not TOKEN:
    raise RuntimeError("Не задан LOLKA_TOKEN")

intents = lolka.Intents.default()
intents.message_content = True
intents.members = True

bot = AntiMatBot(intents=intents)
bot.run(TOKEN)
