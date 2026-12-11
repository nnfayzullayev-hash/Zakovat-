"""
ZakovatBot — alohida bot.
Faqat jamoa ro'yxatdan o'tish + adminga xabar + DOCX ro'yxat.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    BufferedInputFile,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)

import config
from config import ADMIN_IDS, BOT_TOKEN, validate_config
from keep_alive import keep_alive
keep_alive()
from database import (
    get_all_teams,
    get_team_count,
    init_db,
    save_team,
    upsert_user,
)
from docx_builder import build_teams_docx

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
log = logging.getLogger("zakovat")

validate_config()
db = init_db()
bot = Bot(BOT_TOKEN)
dp = Dispatcher()

# user_id -> {"step": "team_name"|"members", "team_name": "..."}
user_state: dict[int, dict] = {}


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🧠 Ro'yxatdan o'tish")],
            [KeyboardButton(text="ℹ️ Yordam")],
        ],
        resize_keyboard=True,
        input_field_placeholder="Menyudan tanlang...",
    )


def clear_state(user_id: int) -> None:
    user_state.pop(user_id, None)


def set_state(user_id: int, **kwargs) -> None:
    user_state[user_id] = dict(kwargs)


def is_admin(user_id: int) -> bool:
    return user_id in ADMIN_IDS


# === Buyruqlar ===

@dp.message(CommandStart())
async def cmd_start(message: Message):
    uid = message.from_user.id
    upsert_user(db, uid, message.from_user.username, message.from_user.full_name)
    clear_state(uid)
    await message.answer(
        "Assalomu alaykum! 🧠 <b>ZakovatBot</b>\n\n"
        "Bu bot orqali jamoa nomi va a'zolar bilan <b>ro'yxatdan o'tishingiz</b> mumkin.\n\n"
        "Boshlash uchun <b>🧠 Ro'yxatdan o'tish</b> tugmasini bosing.",
        reply_markup=main_menu(),
        parse_mode="HTML",
    )


@dp.message(Command("help"))
@dp.message(F.text == "ℹ️ Yordam")
async def cmd_help(message: Message):
    clear_state(message.from_user.id)
    text = (
        "<b>ZakovatBot — yordam</b>\n\n"
        "1. <b>🧠 Ro'yxatdan o'tish</b> — jamoa nomi, keyin a'zolar ism-familiyasi\n"
        "2. Ma'lumotlar adminga avtomatik yuboriladi\n"
        "3. /cancel — joriy amalni bekor qilish\n"
    )
    if is_admin(message.from_user.id):
        text += (
            "\n<b>Admin buyruqlari:</b>\n"
            "• /list — barcha jamoalar DOCX ro'yxati\n"
            "• /count — jami jamoalar soni\n"
        )
    await message.answer(text, parse_mode="HTML", reply_markup=main_menu())


@dp.message(Command("cancel"))
async def cmd_cancel(message: Message):
    clear_state(message.from_user.id)
    await message.answer("Bekor qilindi.", reply_markup=main_menu())


@dp.message(Command("list"))
async def cmd_list(message: Message):
    """Admin: DOCX ro'yxat."""
    if not is_admin(message.from_user.id):
        await message.answer("Bu buyruq faqat adminlar uchun.")
        return
    teams = get_all_teams(db)
    if not teams:
        await message.answer("Hozircha hech qanday jamoa ro'yxatdan o'tmagan.")
        return
    wait = await message.answer(f"📄 {len(teams)} ta jamoa tayyorlanmoqda...")
    try:
        data = build_teams_docx(teams)
        await wait.delete()
        fname = f"zakovat_royxat_{datetime.now().strftime('%Y%m%d_%H%M')}.docx"
        await message.answer_document(
            BufferedInputFile(data, filename=fname),
            caption=f"🧠 Zakovat ro'yxati — jami {len(teams)} ta jamoa",
        )
    except Exception as e:
        log.exception("DOCX xatosi")
        await wait.edit_text(f"❌ Xato: {e}")


@dp.message(Command("count"))
async def cmd_count(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("Bu buyruq faqat adminlar uchun.")
        return
    n = get_team_count(db)
    await message.answer(f"🧠 Jami ro'yxatdan o'tgan jamoalar: <b>{n}</b>", parse_mode="HTML")


# === Ro'yxatdan o'tish ===

@dp.message(F.text == "🧠 Ro'yxatdan o'tish")
async def start_register(message: Message):
    uid = message.from_user.id
    upsert_user(db, uid, message.from_user.username, message.from_user.full_name)
    set_state(uid, step="team_name")
    await message.answer(
        "🧠 <b>Ro'yxatdan o'tish</b>\n\n"
        "1️⃣ <b>Jamoa nomini</b> yozing:\n\n"
        "Bekor qilish: /cancel",
        parse_mode="HTML",
    )


@dp.message(F.text)
async def text_handler(message: Message):
    text = (message.text or "").strip()
    uid = message.from_user.id
    state = user_state.get(uid) or {}
    step = state.get("step")

    # --- 1-bosqich: jamoa nomi ---
    if step == "team_name":
        if len(text) < 2:
            await message.answer("Jamoa nomi juda qisqa (kamida 2 belgi). Qaytadan yozing:")
            return
        if len(text) > 120:
            await message.answer("Jamoa nomi juda uzun (maks. 120 belgi). Qisqaroq yozing:")
            return
        set_state(uid, step="members", team_name=text)
        await message.answer(
            f"✅ Jamoa: <b>{text}</b>\n\n"
            "2️⃣ Endi a'zolarning <b>ism-familiyalarini</b> yuboring.\n"
            "Har birini <b>yangi qatordan</b> yozing yoki vergul bilan:\n\n"
            "<i>Misol:</i>\n"
            "Aliyev Jasur\n"
            "Karimova Dilnoza\n"
            "Toshmatov Sardor\n\n"
            "Bekor qilish: /cancel",
            parse_mode="HTML",
        )
        return

    # --- 2-bosqich: a'zolar ---
    if step == "members":
        team_name = state.get("team_name", "Nomsiz")
        if len(text) < 3:
            await message.answer("A'zolar ro'yxati juda qisqa. Kamida bitta ism yozing:")
            return

        team_id = save_team(
            db,
            user_id=uid,
            username=message.from_user.username,
            full_name=message.from_user.full_name,
            team_name=team_name,
            members=text,
        )
        clear_state(uid)

        members_list = [m.strip() for m in text.replace(",", "\n").split("\n") if m.strip()]
        members_text = "\n".join(f"• {m}" for m in members_list)

        await message.answer(
            f"✅ <b>Ro'yxatdan o'tish muvaffaqiyatli!</b>\n\n"
            f"🆔 Ariza №: <b>{team_id}</b>\n"
            f"👥 Jamoa: <b>{team_name}</b>\n"
            f"👤 A'zolar ({len(members_list)}):\n{members_text}\n\n"
            "Ma'lumotlar adminga yuborildi.",
            parse_mode="HTML",
            reply_markup=main_menu(),
        )

        # Adminga xabar
        admin_msg = (
            f"🧠 <b>Yangi Zakovat arizasi</b>\n\n"
            f"🆔 №{team_id}\n"
            f"👥 Jamoa: <b>{team_name}</b>\n"
            f"👤 A'zolar ({len(members_list)}):\n{members_text}\n\n"
            f"📱 {message.from_user.full_name or ''}\n"
            f"🔗 @{message.from_user.username or 'username yoq'}\n"
            f"🆔 <code>{uid}</code>\n"
            f"🕐 {datetime.now().strftime('%d.%m.%Y %H:%M')}"
        )
        if not ADMIN_IDS:
            log.warning("ADMIN_IDS bo'sh — ariza #%s yuborilmadi", team_id)
        for admin_id in ADMIN_IDS:
            try:
                await bot.send_message(admin_id, admin_msg, parse_mode="HTML")
            except Exception as e:
                log.warning("Adminga (%s) xabar ketmadi: %s", admin_id, e)
        return

    # Holat yo'q — menyuga qaytarish
    await message.answer(
        "Menyudan <b>🧠 Ro'yxatdan o'tish</b> ni tanlang.",
        parse_mode="HTML",
        reply_markup=main_menu(),
    )


async def main():
    log.info("ZakovatBot ishga tushmoqda... Adminlar: %s", ADMIN_IDS or "yo'q")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    finally:
        db.close()
