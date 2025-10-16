# Telegram Bot - Aiogram 3.x

Bu loyiha aiogram 3.x yordamida yaratilgan Telegram bot.

## O'rnatish

1. **Kerakli kutubxonalarni o'rnatish:**
```bash
pip install -r requirements.txt
```

2. **Environment faylini yaratish:**
`.env` faylini yarating va quyidagi ma'lumotlarni kiriting:
```
BOT_TOKEN=your_bot_token_here
ADMIN_ID=your_admin_user_id_here
```

3. **Bot tokenini olish:**
- [@BotFather](https://t.me/BotFather) ga boring
- `/newbot` buyrug'ini yuboring
- Bot nomini va username ni kiriting
- Sizga berilgan token ni `.env` fayliga joylashtiring

## Ishga tushirish

```bash
python main.py
```

## Mavjud funksiyalar

- `/start` - Botni ishga tushirish (O'zbek tilida)
- `/help` - Yordam olish
- `/info` - Foydalanuvchi ma'lumotlari
- `/profile` - Profil ma'lumotlari
- Admin panel - `/admin`, `/stats`, `/broadcast`, `/users`, `/settings`

## Loyiha strukturasi

```
pemiumzayafka/
├── main.py                 # Asosiy bot fayli
├── config.py               # Konfiguratsiya
├── requirements.txt        # Kerakli kutubxonalar
├── handlers/              # Handler fayllari
│   ├── user/             # Foydalanuvchi handlerlari
│   │   ├── __init__.py
│   │   ├── commands.py
│   │   ├── callbacks.py
│   │   └── messages.py
│   └── admin/            # Admin handlerlari
│       ├── __init__.py
│       ├── commands.py
│       ├── callbacks.py
│       └── messages.py
├── database/             # Database fayllari
│   ├── __init__.py
│   └── database.py
├── filters/              # Filter fayllari
│   ├── __init__.py
│   └── admin.py
├── functions/            # Yordamchi funksiyalar
│   ├── __init__.py
│   ├── keyboards.py
│   └── utils.py
├── sessions/             # Session fayllari
│   └── __init__.py
└── README.md             # Bu fayl
```

## Qo'shimcha funksiyalar qo'shish

Botga yangi funksiyalar qo'shish uchun tegishli papkadagi fayllarni tahrirlang va yangi handler lar qo'shing. 