"""ABUDROP Telegram bot (aiogram 3) with phone-number registration."""
from __future__ import annotations

import asyncio
import logging
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# Reuse backend models, phone validation, crypto, and DB session.
_BACKEND_DIR = Path(__file__).resolve().parents[2] / "backend"
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
    ReplyKeyboardRemove,
    WebAppInfo,
)
from sqlalchemy import select

from app.config import settings
from app.core.crypto import CryptoError, encrypt_text
from app.core.phone import (
    PhoneValidationError,
    RegistrationRateLimiter,
    hash_phone,
    normalize_phone_e164,
    verify_telegram_contact,
)
from app.db import SessionLocal
from app.models import User

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("abudrop.bot")

BOT_TOKEN = os.getenv("BOT_TOKEN", "") or settings.telegram_bot_token
MINI_APP_URL = os.getenv("MINI_APP_URL", "http://localhost:5173/market")
SUPPORT_CONTACT = os.getenv("SUPPORT_CONTACT", "@your_support_username")

dp = Dispatcher()
_rate_limiter = RegistrationRateLimiter(max_attempts=5, window_seconds=300)
_MANUAL_PHONE_RE = re.compile(r"^\+?[\d\s\-\(\)]{7,20}$")


def _base_app_url() -> str:
    return MINI_APP_URL.rsplit("/market", 1)[0].rstrip("/")


def _main_menu_keyboard() -> InlineKeyboardMarkup:
    base = _base_app_url()
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎮 Open ABUDROP Market", web_app=WebAppInfo(url=f"{base}/market"))],
            [
                InlineKeyboardButton(text="👤 My Profile", web_app=WebAppInfo(url=f"{base}/profile")),
                InlineKeyboardButton(text="⭐ Favorites", web_app=WebAppInfo(url=f"{base}/favorites")),
            ],
            [
                InlineKeyboardButton(text="🎒 My Inventory", web_app=WebAppInfo(url=f"{base}/inventory")),
                InlineKeyboardButton(text="ℹ️ Help", callback_data="help"),
            ],
        ]
    )


def _contact_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📱 Telefon raqamni yuborish", request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def _is_registered(telegram_id: int) -> bool:
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.telegram_id == telegram_id))
        return bool(user and user.phone_verified)


@dp.message(Command("start"))
async def start(message: Message) -> None:
    if not message.from_user:
        return
    if _is_registered(message.from_user.id):
        await message.answer(
            "💜 ABUDROP'ga xush kelibsiz! Quyidagi bo'limlardan birini tanlang:",
            reply_markup=_main_menu_keyboard(),
        )
        return

    await message.answer(
        "💜 ABUDROP'ga xush kelibsiz!\n\n"
        "Ro'yxatdan o'tish uchun telefon raqamingizni tasdiqlang.\n\n"
        "Quyidagi tugmani bosib, telefon raqamingizni yuboring.",
        reply_markup=_contact_keyboard(),
    )


@dp.message(F.contact)
async def handle_contact(message: Message) -> None:
    if not message.from_user or not message.contact:
        return
    tg_user = message.from_user
    if not _rate_limiter.check_and_record(tg_user.id):
        await message.answer(
            "Juda ko'p urinish. Iltimos, bir necha daqiqadan keyin qayta urinib ko'ring."
        )
        return

    try:
        verify_telegram_contact(message.contact.user_id, tg_user.id)
        e164 = normalize_phone_e164(message.contact.phone_number)
    except PhoneValidationError as exc:
        await message.answer(f"❌ {exc}", reply_markup=_contact_keyboard())
        return

    phone_h = hash_phone(e164, settings.session_secret)
    try:
        encrypted = encrypt_text(e164, settings.trade_url_encryption_key)
    except CryptoError:
        log.exception("Phone encryption key is not configured")
        await message.answer("Tizim xatoligi: shifrlash kaliti sozlanmagan.")
        return

    now = datetime.now(timezone.utc)
    with SessionLocal() as db:
        existing_phone_owner = db.scalar(select(User).where(User.phone_number_hash == phone_h))
        if existing_phone_owner and existing_phone_owner.telegram_id != tg_user.id:
            await message.answer(
                "❌ Bu telefon raqami boshqa Telegram hisobiga allaqachon ulangan.",
                reply_markup=_contact_keyboard(),
            )
            return

        user = db.scalar(select(User).where(User.telegram_id == tg_user.id))
        if user is None:
            user = User(
                telegram_id=tg_user.id,
                username=tg_user.username,
                first_name=tg_user.first_name,
                last_name=tg_user.last_name,
                language_code=tg_user.language_code,
            )
            db.add(user)
        else:
            user.username = tg_user.username
            user.first_name = tg_user.first_name
            user.last_name = tg_user.last_name

        user.phone_number_encrypted = encrypted
        user.phone_number_hash = phone_h
        user.phone_verified = True
        if user.registered_at is None:
            user.registered_at = now
        db.commit()

    await message.answer(
        "✅ Ro'yxatdan muvaffaqiyatli o'tdingiz!\n\n"
        "💜 ABUDROP oilasiga xush kelibsiz.\n\n"
        "Endi CS2 skinlar olamini kashf etishingiz mumkin.",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Asosiy menyu:", reply_markup=_main_menu_keyboard())


@dp.message(Command("help"))
async def help_cmd(message: Message) -> None:
    await message.answer(
        "Buyruqlar:\n/start — boshlash\n/market — marketni ochish\n/support — yordam\n/help — yordam ro'yxati"
    )


@dp.callback_query(F.data == "help")
async def help_callback(callback: CallbackQuery) -> None:
    await callback.answer()
    if callback.message:
        await callback.message.answer(
            f"Buyruqlar:\n/start — boshlash\n/market — marketni ochish\n/support — yordam ({SUPPORT_CONTACT})"
        )


@dp.message(Command("market"))
async def market(message: Message) -> None:
    kb = InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="🎮 Open ABUDROP Market", web_app=WebAppInfo(url=MINI_APP_URL))]]
    )
    await message.answer("Market: skinlarni ko'ring va qidiring.", reply_markup=kb)


@dp.message(Command("support"))
async def support(message: Message) -> None:
    await message.answer(f"Yordam uchun murojaat: {SUPPORT_CONTACT}")


@dp.message(F.text)
async def reject_manual_phone(message: Message) -> None:
    if not message.from_user or not message.text:
        return
    if _MANUAL_PHONE_RE.match(message.text.strip()) and not _is_registered(message.from_user.id):
        await message.answer(
            "❌ Qo'lda yozilgan telefon raqami qabul qilinmaydi.\n"
            "Iltimos, quyidagi «📱 Telefon raqamni yuborish» tugmasini bosing.",
            reply_markup=_contact_keyboard(),
        )


async def main() -> None:
    if not BOT_TOKEN:
        raise SystemExit("BOT_TOKEN is not set. Copy .env.example to .env and add your token.")
    bot = Bot(token=BOT_TOKEN)
    log.info("Bot polling started")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
