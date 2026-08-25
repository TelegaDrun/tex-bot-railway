import asyncio
import os
import logging
from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.filters import CommandStart
from aiogram.enums import ParseMode

# ======================= НАСТРОЙКИ =======================

BOT_TOKEN = os.getenv("BOT_TOKEN", "8924784211:AAHGgyELMNiydFVTYt2aEZ7zzKP3z_woSlo")
GROUP_ID = int(os.getenv("GROUP_ID", "-5307625878"))

SERVER_NAME = "TEX TollyWorld"
SERVER_IP = "play.textollyworld.ru"
SERVER_VERSION = "1.20.4"
SERVER_SITE = "https://textollyworld.ru"
NEWS_URL = "https://t.me/textollyworld"

# ======================= ЛОГИРОВАНИЕ =======================

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(message)s")
logger = logging.getLogger("TEXBot")

# ======================= ХРАНИЛИЩЕ =======================

group_to_user: dict[int, dict] = {}

# ======================= РОУТЕР =======================

router = Router()


def main_menu_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Задать вопрос", callback_data="support"),
         InlineKeyboardButton(text="📢 Новости сервера", url=NEWS_URL)],
        [InlineKeyboardButton(text="👤 Мой профиль", callback_data="profile"),
         InlineKeyboardButton(text="ℹ️ О сервере", callback_data="info")],
    ])


def back_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 В главное меню", callback_data="main_menu")]
    ])


def reply_kb(user_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💬 Ответить пользователю", callback_data=f"reply:{user_id}")]
    ])


# ---- /start ----
@router.message(CommandStart())
async def cmd_start(message: Message):
    if message.chat.type != "private":
        return
    name = message.from_user.first_name
    await message.answer(
        f"🌟 *ДОБРО ПОЖАЛОВАТЬ НА {SERVER_NAME}!*\n\n"
        f"Привет, {name}! 👋\n"
        f"Мы рады видеть тебя на нашем сервере.\n\n"
        f"Выбери действие из меню ниже 👇",
        reply_markup=main_menu_kb(), parse_mode=ParseMode.MARKDOWN,
    )


# ---- Главное меню ----
@router.callback_query(F.data == "main_menu")
async def cb_main_menu(cb: CallbackQuery):
    name = cb.from_user.first_name
    await cb.message.edit_text(
        f"🌟 *ДОБРО ПОЖАЛОВАТЬ НА {SERVER_NAME}!*\n\n"
        f"Привет, {name}! 👋\n"
        f"Мы рады видеть тебя на нашем сервере.\n\n"
        f"Выбери действие из меню ниже 👇",
        reply_markup=main_menu_kb(), parse_mode=ParseMode.MARKDOWN,
    )
    await cb.answer()


# ---- Задать вопрос ----
@router.callback_query(F.data == "support")
async def cb_support(cb: CallbackQuery):
    if cb.message.chat.type != "private":
        await cb.answer("Только в личных сообщениях.", show_alert=True)
        return
    await cb.message.edit_text(
        "📝 *НАПИШИТЕ ВАШЕ ОБРАЩЕНИЕ*\n\n"
        "Напишите ваше обращение, указав *игровой ник*.\n"
        "Мы ответим в ближайшее время.\n\n"
        "_Просто отправьте сообщение следующим._",
        reply_markup=back_kb(), parse_mode=ParseMode.MARKDOWN,
    )
    await cb.answer()


# ---- Мой профиль ----
@router.callback_query(F.data == "profile")
async def cb_profile(cb: CallbackQuery):
    u = cb.from_user
    username = f"@{u.username}" if u.username else "отсутствует"
    await cb.message.edit_text(
        f"👤 *ВАШ ПРОФИЛЬ*\n\n"
        f"🆔 ID: `{u.id}`\n"
        f"📛 Имя: *{u.full_name}*\n"
        f"🔹 Username: {username}\n\n"
        f"_Эти данные видны администраторам при обращении._",
        reply_markup=back_kb(), parse_mode=ParseMode.MARKDOWN,
    )
    await cb.answer()


# ---- О сервере ----
@router.callback_query(F.data == "info")
async def cb_info(cb: CallbackQuery):
    await cb.message.edit_text(
        f"ℹ️ *ИНФОРМАЦИЯ О {SERVER_NAME}*\n\n"
        f"🖥 IP-адрес сервера:\n`{SERVER_IP}`\n\n"
        f"📦 Версия Minecraft:\n`{SERVER_VERSION}`\n\n"
        f"🌐 Официальный сайт:\n[{SERVER_SITE}]({SERVER_SITE})\n\n"
        f"_Подключайся и играй!_ 🎮",
        reply_markup=back_kb(), parse_mode=ParseMode.MARKDOWN,
    )
    await cb.answer()


# ---- Кнопка "Ответить" в группе ----
@router.callback_query(F.data.startswith("reply:"))
async def cb_reply(cb: CallbackQuery):
    user_id = int(cb.data.split(":")[1])
    await cb.message.reply(
        f"✏️ Напишите ответ пользователю (ID: `{user_id}`).\n"
        f"Ответ будет переслан в личные сообщения.",
        parse_mode=ParseMode.MARKDOWN,
    )
    await cb.answer()


# ---- Текст в личке → пересылка в группу ----
@router.message(F.chat.type == "private", ~F.text.startswith("/"))
async def handle_private(message: Message):
    user = message.from_user
    text = message.text
    uname = f"@{user.username}" if user.username else "нет username"

    group_text = (
        f"📩 *НОВОЕ ОБРАЩЕНИЕ С {SERVER_NAME}*\n\n"
        f"👤 Пользователь: *{user.full_name}*\n"
        f"🔹 Username: {uname}\n"
        f"🆔 ID: `{user.id}`\n\n"
        f"💬 *Текст обращения:*\n{text}"
    )

    try:
        sent = await message.bot.send_message(
            chat_id=GROUP_ID, text=group_text,
            reply_markup=reply_kb(user.id), parse_mode=ParseMode.MARKDOWN,
        )
        group_to_user[sent.message_id] = {"user_id": user.id, "name": user.full_name}
    except Exception as e:
        logger.error("Ошибка отправки в группу: %s", e)
        await message.answer("❌ Не удалось отправить. Попробуйте позже.", reply_markup=back_kb())
        return

    await message.answer(
        f"✅ *Ваше сообщение получено!*\n\n"
        f"Администратор *{SERVER_NAME}* ответит вам в ближайшее время.",
        reply_markup=back_kb(), parse_mode=ParseMode.MARKDOWN,
    )


# ---- Ответ администратора в группе → пользователю ----
@router.message(F.chat.id == GROUP_ID, F.reply_to_message)
async def handle_group_reply(message: Message):
    replied = message.reply_to_message
    if replied.from_user.id != message.bot.id:
        return

    data = group_to_user.get(replied.message_id)
    if not data:
        return

    user_id = data["user_id"]
    admin = message.from_user.full_name

    try:
        await message.bot.send_message(
            chat_id=user_id,
            text=(
                f"💬 *Ответ от администратора {SERVER_NAME}*\n\n"
                f"👤 Администратор: *{admin}*\n\n"
                f"📝 *Текст ответа:*\n{message.text}"
            ),
            parse_mode=ParseMode.MARKDOWN,
        )
        await message.answer("✅ Ответ отправлен пользователю.")
    except Exception as e:
        logger.error("Ошибка отправки ответа: %s", e)
        await message.answer("❌ Не удалось доставить ответ.")


# ======================= ЗАПУСК =======================

async def main():
    bot = Bot(token=BOT_TOKEN, parse_mode=ParseMode.MARKDOWN)
    dp = Dispatcher()
    dp.include_router(router)
    logger.info("Бот %s запущен!", SERVER_NAME)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
