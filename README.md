# ZakovatBot

Alohida Telegram bot — faqat **jamoa ro'yxatdan o'tish**.

## Imkoniyatlar

- Jamoa nomi + a'zolar ism-familiyasi bilan ro'yxatdan o'tish
- Har bir ariza **adminga** avtomatik xabar
- Admin: `/list` — barcha jamoalar **DOCX** ro'yxati
- Admin: `/count` — jami soni

## O'rnatish

```bash
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# .env ni to'ldiring: BOT_TOKEN va ADMIN_IDS
python bot.py
```

## .env

```env
BOT_TOKEN=123456:ABC-DEF...
ADMIN_IDS=123456789
```

Telegram user_id ni bilish: [@userinfobot](https://t.me/userinfobot)

## Buyruqlar

| Buyruq | Kim | Nima |
|--------|-----|------|
| /start | hammaga | Boshlash |
| /help | hammaga | Yordam |
| /cancel | hammaga | Bekor qilish |
| /list | admin | DOCX ro'yxat |
| /count | admin | Jami soni |

## Fayllar

```
ZakovatBot/
├── bot.py           # Asosiy bot
├── config.py
├── database.py      # SQLite
├── docx_builder.py  # DOCX generatsiya
├── requirements.txt
├── .env.example
└── README.md
```
