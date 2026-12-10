"""ZakovatBot konfiguratsiyasi."""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = os.getenv("DB_PATH", str(BASE_DIR / "zakovat.db"))

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()

_admin_raw = os.getenv("ADMIN_IDS", "").strip()
ADMIN_IDS: list[int] = []
if _admin_raw:
    for part in _admin_raw.split(","):
        part = part.strip()
        if part.isdigit():
            ADMIN_IDS.append(int(part))


def validate_config() -> None:
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN .env faylida topilmadi.")
    if not ADMIN_IDS:
        print("⚠️  OGOHLANTIRISH: ADMIN_IDS bo'sh — arizalar hech kimga yuborilmaydi.")
