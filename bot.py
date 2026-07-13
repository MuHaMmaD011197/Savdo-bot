import asyncio
import logging
import sqlite3
import urllib.parse
from datetime import datetime

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message,
    CallbackQuery,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage


# ============================================
# SOZLAMALAR
# ============================================

BOT_TOKEN = "8187178757:AAGoq17xRWqzx2eU0vE2BJZh-5marH9Akio"

ADMIN_ID = 7356097969
ADMIN_IDS = [ADMIN_ID]

CARD_NUMBER = "8600 XXXX XXXX XXXX"
CARD_OWNER = "F.I.SH"

ADMIN_CONTACT_USERNAME = "@dzayner01"

REFERRAL_BONUS = 100

# FC OVR ro'yxati
FC_OVR_LIST = [122, 123, 124, 125, 126, 127, 128]

# PUBG parametrlari (foydalanuvchi o'zi yozadi)
PUBG_LEVEL_MIN  = 60
PUBG_LEVEL_MAX  = 100
PUBG_COLL_MIN   = 30
PUBG_COLL_MAX   = 95


# ============================================
# NARXLAR RO'YXATI
# ============================================

PRICES = {
    "fc_point": {
        "title": "⚽ FC Point",
        "info_type": "fc_id",
        "items": [
            {"name": "40+40 Point (2x Bonus)",         "price": 12000,   "contact_only": True},
            {"name": "100+100 Point (2x Bonus)",       "price": 18000,   "contact_only": True},
            {"name": "500+500 Point (2x Bonus)",       "price": 85000,   "contact_only": True},
            {"name": "1.000+1.000 Point (2x Bonus)",   "price": 148000,  "contact_only": True},
            {"name": "2.000+2.000 Point (2x Bonus)",   "price": 298000,  "contact_only": True},
            {"name": "5.000+5.000 Point (2x Bonus)",   "price": 698000,  "contact_only": True},
            {"name": "10.000+10.000 Point (2x Bonus)", "price": 1389000, "contact_only": True},
            {"name": "750 Point",    "price": 78000,   "contact_only": True},
            {"name": "1.500 Point",  "price": 148000,  "contact_only": True},
            {"name": "3.000 Point",  "price": 278000,  "contact_only": True},
            {"name": "7.500 Point",  "price": 698000,  "contact_only": True},
            {"name": "15.000 Point", "price": 1389000, "contact_only": True},
            {"name": "Star Pass",    "price": 80000,   "contact_only": True},
            {"name": "Daily Booster 150 (18k min)", "price": 18000, "contact_only": True},
            {"name": "Daily Booster 150 (38k min)", "price": 38000, "contact_only": True},
            {"name": "Daily Booster 400 (68k min)", "price": 68000, "contact_only": True},
            {"name": "Daily Booster 850 (78k min)", "price": 78000, "contact_only": True},
        ],
    },
    "uc": {
        "title": "🎮 UC (PUBG Mobile)",
        "info_type": "pubg_id",
        "items": [
            {"name": "60 UC",     "price": 14000},
            {"name": "120 UC",    "price": 28000},
            {"name": "180 UC",    "price": 42000},
            {"name": "325 UC",    "price": 65000},
            {"name": "385 UC",    "price": 79000},
            {"name": "445 UC",    "price": 93000},
            {"name": "505 UC",    "price": 107000},
            {"name": "660 UC",    "price": 125000},
            {"name": "720 UC",    "price": 139000},
            {"name": "780 UC",    "price": 153000},
            {"name": "985 UC",    "price": 190000},
            {"name": "1.320 UC",  "price": 250000},
            {"name": "1.800 UC",  "price": 320000},
            {"name": "2.125 UC",  "price": 385000},
            {"name": "2.460 UC",  "price": 445000},
            {"name": "3.850 UC",  "price": 590000},
            {"name": "4.510 UC",  "price": 715000},
            {"name": "5.650 UC",  "price": 910000},
            {"name": "8.100 UC",  "price": 1250000},
            {"name": "11.950 UC", "price": 1840000},
            {"name": "24.300 UC", "price": 3750000},
            {"name": "81.000 UC", "price": 12500000},
        ],
    },
    "premium": {
        "title": "🌟 Telegram Premium",
        "items": [
            {"name": "1 oy",                 "price": 45000,  "contact_only": True},
            {"name": "3 oy",                 "price": 180000, "info_type": "gift_username_direct"},
            {"name": "6 oy",                 "price": 240000, "info_type": "gift_username_direct"},
            {"name": "12 oy (gift)",         "price": 410000, "info_type": "gift_username_direct"},
            {"name": "12 oy (akk ga kirib)", "price": 300000, "contact_only": True},
        ],
    },
    "stars": {
        "title": "✨ Telegram Stars",
        "info_type": "stars_username",
        "items": [
            {"name": "100 Stars",   "price": 30000},
            {"name": "150 Stars",   "price": 45000},
            {"name": "250 Stars",   "price": 70000},
            {"name": "350 Stars",   "price": 90000},
            {"name": "500 Stars",   "price": 130000},
            {"name": "750 Stars",   "price": 190000},
            {"name": "1.000 Stars", "price": 245000},
            {"name": "Ko'proq miqdor uchun admin bilan bog'laning", "price": 0, "contact_only": True},
        ],
    },
}



# ============================================
# PREMIUM EMOJI
# ============================================
# Ishlatish: E("soccer") → <tg-emoji emoji-id='..'>⚽</tg-emoji>
# Premium obuna bo'lmasa — faqat fallback emoji ko'rinadi

PREMIUM_EMOJIS = {
    "soccer":    ("5373026167722876724",  "⚽"),
    "pubg":      ("5379748167671814144",  "🎮"),
    "premium":   ("5431815452437257407",  "🌟"),
    "stars":     ("5445284980978621387",  "✨"),
    "market":    ("5372981976804366741",  "🛒"),
    "referral":  ("5373141891321699086",  "👥"),
    "orders":    ("5373026823500491630",  "📋"),
    "money":     ("5373168620994476862",  "💰"),
    "card":      ("5373254067025999118",  "💳"),
    "gift":      ("5373233745855180595",  "🎁"),
    "check":     ("5373141537775955936",  "✅"),
    "cross":     ("5373141537775955936",  "❌"),
    "back":      ("5373254067025999118",  "⬅️"),
    "hello":     ("5373026167722876724",  "👋"),
    "id":        ("5373168620994476862",  "🆔"),
    "bell":      ("5373141891321699086",  "🔔"),
    "stat":      ("5373026823500491630",  "📊"),
    "fire":      ("5371527640383520798",  "🔥"),
    "crown":     ("5373044791099166918",  "👑"),
    "diamond":   ("5373189734373482626",  "💎"),
}

def E(name: str) -> str:
    """Premium emoji qaytaradi. Premium yo'q bo'lsa fallback emoji ko'rinadi."""
    if name not in PREMIUM_EMOJIS:
        return ""
    emoji_id, fallback = PREMIUM_EMOJIS[name]
    return f"<tg-emoji emoji-id=\'{emoji_id}\'>{fallback}</tg-emoji>"

# ============================================
# MA'LUMOTLAR BAZASI (SQLite)
# ============================================

DB_FILE = "bot_data.db"


def db_init():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id          INTEGER PRIMARY KEY,
            username         TEXT,
            full_name        TEXT,
            joined_at        TEXT,
            referral_balance INTEGER DEFAULT 0,
            referred_by      INTEGER DEFAULT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      INTEGER,
            username     TEXT,
            full_name    TEXT,
            category     TEXT,
            item_name    TEXT,
            price        INTEGER,
            extra_info   TEXT,
            status       TEXT DEFAULT 'pending',
            paid_by_ref  INTEGER DEFAULT 0,
            created_at   TEXT
        )
    """)

    # Akkauntlar jadvali
    c.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            game         TEXT NOT NULL,
            title        TEXT NOT NULL,
            description  TEXT,
            price        INTEGER NOT NULL,
            ovr          INTEGER,
            rank         TEXT,
            coll_rank    TEXT,
            media_id     TEXT,
            media_type   TEXT DEFAULT 'photo',
            status       TEXT DEFAULT 'available',
            created_at   TEXT
        )
    """)

    # Promokodlar jadvali
    c.execute("""
        CREATE TABLE IF NOT EXISTS promocodes (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            code         TEXT UNIQUE NOT NULL,
            reward_type  TEXT NOT NULL,
            reward_value INTEGER NOT NULL,
            max_uses     INTEGER NOT NULL,
            used_count   INTEGER DEFAULT 0,
            created_at   TEXT
        )
    """)

    # Promokod ishlatganlar jadvali
    c.execute("""
        CREATE TABLE IF NOT EXISTS promo_uses (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            code      TEXT NOT NULL,
            user_id   INTEGER NOT NULL,
            used_at   TEXT
        )
    """)

    for col, definition in [
        ("referral_balance", "INTEGER DEFAULT 0"),
        ("referred_by",      "INTEGER DEFAULT NULL"),
    ]:
        try:
            c.execute(f"ALTER TABLE users ADD COLUMN {col} {definition}")
        except Exception:
            pass
    try:
        c.execute("ALTER TABLE orders ADD COLUMN paid_by_ref INTEGER DEFAULT 0")
    except Exception:
        pass

    # Reytinglar jadvali
    c.execute("""
        CREATE TABLE IF NOT EXISTS ratings (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id   INTEGER UNIQUE,
            user_id    INTEGER,
            stars      INTEGER,
            created_at TEXT
        )
    """)

    conn.commit()
    conn.close()




# ── Promokod DB funksiyalari ─────────────────────────────────────────────────

def db_save_rating(order_id, user_id, stars):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO ratings (order_id, user_id, stars, created_at)
            VALUES (?, ?, ?, ?)
        """, (order_id, user_id, stars, datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
    except sqlite3.IntegrityError:
        pass  # Allaqachon baho berilgan
    conn.close()


def db_get_avg_rating():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT AVG(stars), COUNT(*) FROM ratings")
    row = c.fetchone()
    conn.close()
    avg  = round(row[0], 1) if row[0] else 0
    count = row[1] or 0
    return avg, count


def db_add_promo(code, reward_type, reward_value, max_uses):
    """Yangi promokod qo'shish. True=muvaffaqiyatli, False=allaqachon mavjud."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO promocodes (code, reward_type, reward_value, max_uses, used_count, created_at)
            VALUES (?, ?, ?, ?, 0, ?)
        """, (code.upper(), reward_type, reward_value, max_uses,
              datetime.now().strftime("%Y-%m-%d %H:%M")))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        conn.close()
        return False


def db_get_promo(code):
    """Promokodni qaytaradi yoki None."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM promocodes WHERE code = ?", (code.upper(),))
    row = c.fetchone()
    conn.close()
    return row


def db_promo_already_used(code, user_id):
    """Foydalanuvchi bu kodni avval ishlatganmi?"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id FROM promo_uses WHERE code = ? AND user_id = ?",
              (code.upper(), user_id))
    row = c.fetchone()
    conn.close()
    return row is not None


def db_use_promo(code, user_id):
    """Promokodni ishlatish: used_count +1, promo_uses ga yozish."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE promocodes SET used_count = used_count + 1 WHERE code = ?",
              (code.upper(),))
    c.execute("INSERT INTO promo_uses (code, user_id, used_at) VALUES (?, ?, ?)",
              (code.upper(), user_id, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()


def db_get_all_promos():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT code, reward_type, reward_value, max_uses, used_count, created_at FROM promocodes ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows


def db_delete_promo(code):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM promocodes WHERE code = ?", (code.upper(),))
    deleted = c.rowcount
    conn.commit()
    conn.close()
    return deleted > 0

def db_save_user(user_id, username, full_name, referred_by=None):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    exists = c.fetchone()
    if not exists:
        c.execute("""
            INSERT INTO users (user_id, username, full_name, joined_at, referral_balance, referred_by)
            VALUES (?, ?, ?, ?, 0, ?)
        """, (user_id, username or "", full_name,
              datetime.now().strftime("%Y-%m-%d %H:%M"), referred_by))
        conn.commit()
        conn.close()
        return True
    else:
        c.execute("UPDATE users SET username=?, full_name=? WHERE user_id=?",
                  (username or "", full_name, user_id))
        conn.commit()
        conn.close()
        return False


def db_add_referral_balance(user_id, amount):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE users SET referral_balance = referral_balance + ? WHERE user_id = ?",
              (amount, user_id))
    conn.commit()
    conn.close()


def db_get_referral_balance(user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT referral_balance FROM users WHERE user_id = ?", (user_id,))
    row = c.fetchone()
    conn.close()
    return row[0] if row else 0


def db_get_referral_count(user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users WHERE referred_by = ?", (user_id,))
    count = c.fetchone()[0]
    conn.close()
    return count


def db_reset_referral_by_username(username):
    username = username.lstrip("@").lower()
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT user_id FROM users WHERE LOWER(username) = ?", (username,))
    row = c.fetchone()
    if not row:
        conn.close()
        return False, 0
    user_id = row[0]
    c.execute("SELECT COUNT(*) FROM users WHERE referred_by = ?", (user_id,))
    ref_count = c.fetchone()[0]
    c.execute("UPDATE users SET referral_balance = 0 WHERE user_id = ?", (user_id,))
    c.execute("UPDATE users SET referred_by = NULL WHERE referred_by = ?", (user_id,))
    conn.commit()
    conn.close()
    return True, ref_count


def db_save_order(user_id, username, full_name, category, item_name,
                  price, extra_info="", paid_by_ref=0):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        INSERT INTO orders
            (user_id, username, full_name, category, item_name, price,
             extra_info, status, paid_by_ref, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'pending', ?, ?)
    """, (user_id, username or "", full_name, category, item_name, price,
          extra_info or "", paid_by_ref,
          datetime.now().strftime("%Y-%m-%d %H:%M")))
    order_id = c.lastrowid
    conn.commit()
    conn.close()
    return order_id


def db_update_order_status(order_id, status):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
    conn.commit()
    conn.close()


def db_get_user_orders(user_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT id, category, item_name, price, extra_info, status, created_at, paid_by_ref
        FROM orders WHERE user_id = ?
        ORDER BY id DESC LIMIT 10
    """, (user_id,))
    rows = c.fetchall()
    conn.close()
    return rows


def db_get_stats():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM users")
    total_users = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM orders")
    total_orders = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM orders WHERE status = 'approved'")
    approved = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM orders WHERE status = 'rejected'")
    rejected = c.fetchone()[0]
    c.execute("SELECT COUNT(*) FROM orders WHERE status = 'pending'")
    pending = c.fetchone()[0]
    c.execute("SELECT SUM(price) FROM orders WHERE status = 'approved'")
    total_sum = c.fetchone()[0] or 0
    c.execute("""
        SELECT category, COUNT(*) as cnt FROM orders
        WHERE status = 'approved'
        GROUP BY category ORDER BY cnt DESC LIMIT 1
    """)
    top_cat = c.fetchone()
    c.execute("SELECT COUNT(*) FROM accounts WHERE status = 'available'")
    acc_count = c.fetchone()[0]
    conn.close()
    return {
        "total_users": total_users,
        "total_orders": total_orders,
        "approved": approved,
        "rejected": rejected,
        "pending": pending,
        "total_sum": total_sum,
        "top_category": top_cat[0] if top_cat else "—",
        "acc_count": acc_count,
    }


def db_get_all_user_ids():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT user_id FROM users")
    rows = [r[0] for r in c.fetchall()]
    conn.close()
    return rows


# ── Akkaunt bozori DB funksiyalari ──────────────────────────────────────────

def db_add_account(game, title, description, price, media_id, media_type,
                   ovr=None, rank=None, coll_rank=None):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        INSERT INTO accounts
            (game, title, description, price, ovr, rank, coll_rank,
             media_id, media_type, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'available', ?)
    """, (game, title, description, price, ovr, rank, coll_rank,
          media_id, media_type, datetime.now().strftime("%Y-%m-%d %H:%M")))
    acc_id = c.lastrowid
    conn.commit()
    conn.close()
    return acc_id


def db_get_fc_accounts(ovr):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT id, title, description, price, media_id, media_type
        FROM accounts
        WHERE game = 'fc' AND ovr = ? AND status = 'available'
        ORDER BY price ASC
    """, (ovr,))
    rows = c.fetchall()
    conn.close()
    return rows


def db_get_pubg_accounts(level, coll):
    """level va coll raqam sifatida keladi (int).
    Bazada rank=level raqami (str), coll_rank=coll raqami (str) saqlanadi."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        SELECT id, title, description, price, media_id, media_type
        FROM accounts
        WHERE game = 'pubg' AND CAST(rank AS INTEGER) = ? AND CAST(coll_rank AS INTEGER) = ?
          AND status = 'available'
        ORDER BY price ASC
    """, (level, coll))
    rows = c.fetchall()
    conn.close()
    return rows


def db_get_account(acc_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM accounts WHERE id = ?", (acc_id,))
    row = c.fetchone()
    conn.close()
    return row


def db_mark_account_sold(acc_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE accounts SET status = 'sold' WHERE id = ?", (acc_id,))
    conn.commit()
    conn.close()


def db_delete_account(acc_id):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM accounts WHERE id = ?", (acc_id,))
    conn.commit()
    conn.close()


def db_get_all_accounts(game=None):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    if game:
        c.execute("""
            SELECT id, game, title, price, ovr, rank, coll_rank, status
            FROM accounts WHERE game = ? ORDER BY id DESC
        """, (game,))
    else:
        c.execute("""
            SELECT id, game, title, price, ovr, rank, coll_rank, status
            FROM accounts ORDER BY id DESC
        """)
    rows = c.fetchall()
    conn.close()
    return rows


# ============================================
# BOT ISHGA TAYYORGARLIK
# ============================================
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


# ============================================
# HOLATLAR
# ============================================
class OrderState(StatesGroup):
    waiting_for_receipt    = State()
    waiting_for_extra_info = State()
    waiting_for_promo      = State()   # promokod kiritish


class BroadcastState(StatesGroup):
    waiting_for_message = State()
    confirm             = State()


class AdminState(StatesGroup):
    reset_referral_waiting = State()
    # Akk qo'shish bosqichlari
    add_acc_game        = State()
    add_acc_title       = State()
    add_acc_desc        = State()
    add_acc_price       = State()
    add_acc_ovr         = State()   # FC uchun
    add_acc_rank        = State()   # PUBG level (raqam)
    add_acc_coll        = State()   # PUBG kolleksiya (raqam)
    add_acc_media       = State()   # rasm yoki video
    # Promokod qo'shish bosqichlari
    promo_code          = State()
    promo_type          = State()
    promo_value         = State()
    promo_limit         = State()


class AccBuyState(StatesGroup):
    fc_ovr_chosen       = State()   # OVR tanlandi
    pubg_coll_input     = State()   # PUBG kolleksiya sonini yozish
    pubg_level_input    = State()   # PUBG level sonini yozish
    waiting_receipt     = State()   # chek kutilmoqda


# ============================================
# YORDAMCHI FUNKSIYALAR
# ============================================
def main_menu_keyboard():
    buttons = [
        [InlineKeyboardButton(text="🎁 Donat qilish",     callback_data="donat_menu")],
        [InlineKeyboardButton(text="🎮 Akkaunt bozori",   callback_data="acc_market")],
        [
            InlineKeyboardButton(text="💰 Balansim",  callback_data="my_balance"),
            InlineKeyboardButton(text="🎫 Promo-kod", callback_data="enter_promo"),
        ],
        [InlineKeyboardButton(text="📋 Mening buyurtmalarim", callback_data="my_orders")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def donat_menu_keyboard():
    """Donat bo'limlari: FC, UC, Premium, Stars"""
    buttons = []
    for key, data in PRICES.items():
        buttons.append(
            [InlineKeyboardButton(text=data["title"], callback_data=f"category:{key}")]
        )
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# ESLATMA: InlineKeyboardButton matni HTML parse_mode qo'llab-quvvatlamaydi,
# shuning uchun tugma matnlarida premium emoji ishlatib bo'lmaydi.
# Premium emoji faqat xabar matnlarida ishlaydi.


def items_keyboard(category):
    items = PRICES[category]["items"]
    buttons = []
    for idx, item in enumerate(items):
        if item["price"] == 0:
            text = item["name"]
        else:
            text = f"{item['name']} — {item['price']:,} so'm".replace(",", " ")
        buttons.append(
            [InlineKeyboardButton(text=text, callback_data=f"item:{category}:{idx}")]
        )
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_donat")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def payment_keyboard(has_promo=False):
    kb = [
        [InlineKeyboardButton(text="💳 Chek yuborish (karta orqali)", callback_data="pay_card")],
        [InlineKeyboardButton(text="💰 Balansdan to'lash",            callback_data="pay_referral")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=kb)


def acc_payment_keyboard():
    """Akk sotib olishda faqat karta"""
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 Chek yuborish (karta orqali)", callback_data="acc_pay_card")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="acc_market")],
    ])


def admin_decision_keyboard(user_id, order_id):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"approve:{user_id}:{order_id}"),
            InlineKeyboardButton(text="❌ Soxta chek", callback_data=f"reject:{user_id}:{order_id}"),
        ],
        [
            InlineKeyboardButton(text="📦 Buyurtma yuborildi", callback_data=f"delivered:{user_id}:{order_id}"),
        ],
    ])


def is_admin(user_id):
    return user_id in ADMIN_IDS


STATUS_EMOJI = {
    "pending":  "⏳ Kutilmoqda",
    "approved": "✅ Tasdiqlandi",
    "rejected": "❌ Rad etildi",
}

EXTRA_INFO_PROMPTS = {
    "fc_id":                "🆔 FC Mobile ID / username'ingizni yozib yuboring:",
    "pubg_id":              "🆔 PUBG Mobile ID raqamingizni yozib yuboring:",
    "stars_username":       "👤 Stars kimga yuborilishi kerak? Telegram username'ni yozing (masalan @someone):",
    "gift_username_direct": "🎁 Gift kimga yuborilishi kerak? Telegram username'ni yozing (masalan @someone):",
}

back_kb = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_menu")]]
)


# ============================================
# /start
# ============================================
@dp.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    user = message.from_user
    args = message.text.split()
    referred_by = None
    if len(args) > 1 and args[1].startswith("ref_"):
        try:
            ref_id = int(args[1][4:])
            if ref_id != user.id:
                referred_by = ref_id
        except ValueError:
            pass

    is_new = db_save_user(user.id, user.username, user.full_name, referred_by=referred_by)
    if is_new and referred_by:
        db_add_referral_balance(referred_by, REFERRAL_BONUS)
        try:
            await bot.send_message(
                chat_id=referred_by,
                text=f"🎉 Siz taklif qilgan do'stingiz botga qo'shildi!\n"
                     f"💰 Hisobingizga +{REFERRAL_BONUS} so'm bonus qo'shildi.",
            )
        except Exception:
            pass

    await message.answer(
        f"{E('hello')} <b>Assalomu alaykum!</b>\n\n"
        f"Botimizga xush kelibsiz. Quyidagi xizmatlardan birini tanlang:",
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


# ============================================
# Referral
# ============================================
@dp.callback_query(F.data == "my_balance")
async def my_balance(callback: CallbackQuery):
    user    = callback.from_user
    balance = db_get_referral_balance(user.id)
    count   = db_get_referral_count(user.id)
    bot_info = await bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start=ref_{user.id}"
    balance_text = f"{balance:,}".replace(",", " ")
    await callback.message.edit_text(
        f"💰 <b>Balansim</b>\n\n"
        f"Umumiy balans: <b>{balance_text} so'm</b>\n\n"
        f"━━━━━━━━━━━━━━━\n"
        f"👥 <b>Referral tizimi</b>\n"
        f"Har bir taklif qilgan do'stingiz uchun +{REFERRAL_BONUS} so'm!\n"
        f"Taklif qilganlar soni: <b>{count} ta</b>\n\n"
        f"🔗 Taklif havolangiz:\n<code>{ref_link}</code>\n\n"
        f"━━━━━━━━━━━━━━━\n"
        f"🎫 Promo-kod bonuslari ham shu balansga qo'shiladi.",
        parse_mode="HTML", reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🎫 Promo-kod kiritish", callback_data="enter_promo")],
            [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_menu")],
        ]),
    )
    await callback.answer()


# ============================================
# Buyurtma tarixi
# ============================================
@dp.callback_query(F.data == "my_orders")
async def my_orders(callback: CallbackQuery):
    orders = db_get_user_orders(callback.from_user.id)
    if not orders:
        await callback.answer("Sizda hali buyurtmalar yo'q.", show_alert=True)
        return
    text = "📋 <b>Sizning so'nggi buyurtmalaringiz:</b>\n\n"
    for o in orders:
        oid, category, item_name, price, extra_info, status, created_at, paid_by_ref = o
        price_text  = f"{price:,}".replace(",", " ")
        status_text = STATUS_EMOJI.get(status, status)
        pay_type    = "🎁 Referral" if paid_by_ref else "💳 Karta"
        text += f"<b>#{oid}</b> | {created_at}\n🛒 {item_name}\n💰 {price_text} so'm | {pay_type}\n📌 {status_text}\n"
        if extra_info:
            text += f"ℹ️ {extra_info}\n"
        text += "─────────────────\n"
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=back_kb)
    await callback.answer()


# ============================================
# Kategoriya tanlash
# ============================================
@dp.callback_query(F.data.startswith("category:"))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    category = callback.data.split(":", 1)[1]
    data = PRICES.get(category)
    if not data:
        await callback.answer("Bu bo'lim hali mavjud emas.", show_alert=True)
        return
    await callback.message.edit_text(
        f"{data['title']}\n\nKerakli miqdorni tanlang:",
        reply_markup=items_keyboard(category),
    )
    await callback.answer()



@dp.callback_query(F.data == "donat_menu")
async def donat_menu(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🎁 <b>Donat qilish</b>\n\nQaysi xizmatni tanlaysiz?",
        parse_mode="HTML",
        reply_markup=donat_menu_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        "👋 Quyidagi xizmatlardan birini tanlang:",
        reply_markup=main_menu_keyboard(),
    )
    await callback.answer()


@dp.callback_query(F.data == "back_to_donat")
async def back_to_donat(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "🎁 <b>Donat qilish</b>\n\nQaysi xizmatni tanlaysiz?",
        parse_mode="HTML",
        reply_markup=donat_menu_keyboard(),
    )
    await callback.answer()


# ============================================
# Narx/miqdor tanlash
# ============================================
@dp.callback_query(F.data.startswith("item:"))
async def choose_item(callback: CallbackQuery, state: FSMContext):
    _, category, idx_str = callback.data.split(":")
    idx  = int(idx_str)
    item = PRICES[category]["items"][idx]
    category_title = PRICES[category]["title"]
    info_type = item.get("info_type", PRICES[category].get("info_type"))

    await state.update_data(
        category=category, category_title=category_title,
        item_name=item["name"], item_price=item["price"], info_type=info_type,
    )

    if item.get("contact_only"):
        await state.clear()
        user = callback.from_user
        username_part = f"@{user.username}" if user.username else f"ID: {user.id}"
        if item["price"] > 0:
            price_text = f"{item['price']:,}".replace(",", " ")
            order_info = f"Buyurtma: {category_title} — {item['name']} ({price_text} so'm)"
        else:
            order_info = f"Buyurtma: {category_title} — {item['name']}"
            price_text = ""
        contact_msg = item.get("contact_msg", "")
        if contact_msg:
            prefilled = f"Salom! {contact_msg}.\n\nFoydalanuvchi: {user.full_name} ({username_part})"
        else:
            prefilled = f"Salom! Men buyurtma bermoqchiman:\n\n{order_info}\n\nFoydalanuvchi: {user.full_name} ({username_part})"
        admin_url = f"https://t.me/{ADMIN_CONTACT_USERNAME.lstrip('@')}?text={urllib.parse.quote(prefilled)}"
        display_price = f"\n💰 Narx: {price_text} so'm" if item["price"] > 0 else ""
        await callback.message.edit_text(
            f"🛒 {category_title} — {item['name']}{display_price}\n\n"
            f"Bu variant uchun adminimiz bilan bog'laning.\nTugmani bosganda buyurtmangiz avtomatik yoziladi 👇",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="👤 Admin bilan bog'lanish", url=admin_url)],
                [InlineKeyboardButton(text="⬅️ Orqaga", callback_data=f"category:{category}")],
            ]),
        )
        await callback.answer()
        return

    if info_type in EXTRA_INFO_PROMPTS:
        await state.set_state(OrderState.waiting_for_extra_info)
        await callback.message.edit_text(EXTRA_INFO_PROMPTS[info_type])
        await callback.answer()
        return

    await show_payment_choice(callback.message, item, category_title)
    await state.set_state(OrderState.waiting_for_receipt)
    await callback.answer()


async def show_payment_choice(message, item: dict, category_title: str, promo_info: str = ""):
    orig_price  = item["price"]
    final_price = item.get("final_price", orig_price)
    price_text  = f"{orig_price:,}".replace(",", " ")

    if promo_info:
        final_text = f"{final_price:,}".replace(",", " ")
        price_line = (
            f"💰 Narx: <s>{price_text}</s> → <b>{final_text} so'm</b>\n"
            f"🎫 {promo_info}\n"
        )
        has_promo = True
    else:
        price_line = f"💰 Narx: {price_text} so'm\n"
        has_promo  = False

    text = (
        f"🛒 Buyurtma: {category_title} — {item['name']}\n"
        f"{price_line}\nTo'lov usulini tanlang:"
    )
    try:
        await message.edit_text(text, parse_mode="HTML", reply_markup=payment_keyboard(has_promo))
    except Exception:
        await message.answer(text, parse_mode="HTML", reply_markup=payment_keyboard(has_promo))



@dp.callback_query(F.data == "enter_promo")
async def enter_promo_ask(callback: CallbackQuery, state: FSMContext):
    await state.set_state(OrderState.waiting_for_promo)
    # Agar to'lov jarayonida bo'lsa orqaga payment, bo'lmasa menyuga qaytadi
    cur_data = await state.get_data()
    back_cb  = "promo_back" if cur_data.get("item_name") else "back_to_menu"
    await callback.message.edit_text(
        "🎫 <b>Promo-kod</b>\n\nKodingizni yozing:",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Orqaga", callback_data=back_cb)]
        ]),
    )
    await callback.answer()


@dp.callback_query(F.data == "promo_back")
async def promo_back(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    # Agar to'lov jarayonida bo'lsa — to'lov sahifasiga qaytadi
    if data.get("item_name"):
        await state.set_state(OrderState.waiting_for_receipt)
        item = {"name": data["item_name"], "price": data["item_price"]}
        await show_payment_choice(callback.message, item, data["category_title"])
    else:
        # Menyudan kirgan bo'lsa — asosiy menyuga qaytadi
        await state.clear()
        await callback.message.edit_text(
            "👋 Quyidagi xizmatlardan birini tanlang:",
            reply_markup=main_menu_keyboard(),
        )
    await callback.answer()


@dp.message(OrderState.waiting_for_promo, F.text)
async def promo_check(message: Message, state: FSMContext):
    code    = message.text.strip().upper()
    user_id = message.from_user.id
    data    = await state.get_data()

    promo = db_get_promo(code)

    # Kod topilmadimi?
    if not promo:
        await message.answer(
            "❌ Bunday promo-kod mavjud emas. Qaytadan kiriting yoki bekor qiling:",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="promo_back")]
            ]),
        )
        return

    # promo = (id, code, reward_type, reward_value, max_uses, used_count, created_at)
    _, p_code, reward_type, reward_value, max_uses, used_count, _ = promo

    # Limit tugaganmi?
    if used_count >= max_uses:
        await message.answer(
            "❌ Bu promo-kodning limiti tugagan.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="promo_back")]
            ]),
        )
        return

    # Avval ishlatilganmi?
    if db_promo_already_used(code, user_id):
        await message.answer(
            "❌ Siz bu promo-kodni allaqachon ishlatgansiz.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="⬅️ Bekor qilish", callback_data="promo_back")]
            ]),
        )
        return

    # Hamma tekshiruvlar o'tdi
    # Agar foydalanuvchi menyudan (to'lov jarayonisiz) promo kiritgan bo'lsa
    if not data.get("item_name"):
        # Bonus turi -> balansga qo'shiladi
        if reward_type == "bonus":
            db_use_promo(code, user_id)
            db_add_referral_balance(user_id, reward_value)
            new_bal = db_get_referral_balance(user_id)
            new_bal_text = f"{new_bal:,}".replace(",", " ")
            await state.clear()
            await message.answer(
                f"✅ Promo-kod <b>{code}</b> aktivlashtirildi!\n"
                f"💰 Hisobingizga <b>+{reward_value:,} so'm</b> qo'shildi.\n"
                f"💰 Yangi balans: <b>{new_bal_text} so'm</b>".replace(",", " "),
                parse_mode="HTML",
                reply_markup=back_kb,
            )
        else:
            # Chegirma kodi faqat xarid paytida ishlatiladi
            await message.answer(
                f"ℹ️ <b>{code}</b> kodi chegirma kodi.\n"
                f"Bu kodni xarid qilayotganda ishlatishingiz mumkin.",
                parse_mode="HTML",
                reply_markup=back_kb,
            )
        return

    # To'lov jarayonida bo'lsa — narxni hisoblash
    orig_price = data["item_price"]

    if reward_type == "discount":
        discount    = int(orig_price * reward_value / 100)
        final_price = max(0, orig_price - discount)
        promo_info  = f"Chegirma: -{reward_value}% (-{discount:,} so'm)".replace(",", " ")
    else:
        final_price = orig_price
        promo_info  = f"Bonus: +{reward_value:,} so'm referral hisobiga".replace(",", " ")

    await state.update_data(
        promo_code=code,
        promo_type=reward_type,
        promo_value=reward_value,
        final_price=final_price,
    )
    await state.set_state(OrderState.waiting_for_receipt)

    item = {
        "name":        data["item_name"],
        "price":       orig_price,
        "final_price": final_price,
    }
    await show_payment_choice(message, item, data["category_title"], promo_info)


@dp.message(OrderState.waiting_for_promo)
async def promo_wrong_type(message: Message):
    await message.answer("✍️ Iltimos, promo-kodni matn ko'rinishida yozing.")

@dp.callback_query(F.data == "pay_card", OrderState.waiting_for_receipt)
async def pay_by_card(callback: CallbackQuery, state: FSMContext):
    data        = await state.get_data()
    orig_price  = data["item_price"]
    final_price = data.get("final_price", orig_price)
    price_text  = f"{final_price:,}".replace(",", " ")

    promo_line = ""
    if data.get("promo_code"):
        if data["promo_type"] == "discount":
            promo_line = f"🎫 Promo-kod <b>{data['promo_code']}</b>: -{data['promo_value']}% chegirma\n"
        else:
            promo_line = f"🎫 Promo-kod <b>{data['promo_code']}</b>: +{data['promo_value']:,} so'm bonus\n".replace(",", " ")

    await callback.message.edit_text(
        f"🛒 Buyurtma: {data['category_title']} — {data['item_name']}\n"
        f"💰 To'lov miqdori: <b>{price_text} so'm</b>\n"
        f"{promo_line}\n"
        f"💳 To'lovni quyidagi kartaga o'tkazing:\n<code>{CARD_NUMBER}</code>\n"
        f"👤 Karta egasi: {CARD_OWNER}\n\n"
        f"✅ To'lovni amalga oshirgach, chekni (screenshot) shu yerga rasm qilib yuboring.",
        parse_mode="HTML",
    )
    await state.update_data(pay_method="card")
    await callback.answer()


@dp.callback_query(F.data == "pay_referral", OrderState.waiting_for_receipt)
async def pay_by_referral(callback: CallbackQuery, state: FSMContext):
    data    = await state.get_data()
    user_id = callback.from_user.id
    price   = data["item_price"]
    balance = db_get_referral_balance(user_id)
    price_text   = f"{price:,}".replace(",", " ")
    balance_text = f"{balance:,}".replace(",", " ")
    if balance < price:
        shortage_text = f"{price - balance:,}".replace(",", " ")
        await callback.answer(
            f"❌ Referral hisobingiz yetarli emas!\n"
            f"Kerak: {price_text} so'm\nHisobingizda: {balance_text} so'm\n"
            f"Yetishmayapti: {shortage_text} so'm", show_alert=True,
        )
        return
    db_add_referral_balance(user_id, -price)
    user = callback.from_user
    extra_info = data.get("extra_info", "")
    order_id = db_save_order(user_id, user.username, user.full_name,
                             data["category_title"], data["item_name"], price, extra_info, 1)
    new_balance_text = f"{balance - price:,}".replace(",", " ")
    order_text = (
        f"🆕 <b>Yangi buyurtma #{order_id}!</b>\n\n"
        f"👤 {user.full_name} (@{user.username or 'yo\'q'})\n"
        f"🆔 ID: <code>{user_id}</code>\n"
        f"🛒 {data['category_title']} — {data['item_name']}\n"
        f"💰 {price_text} so'm\n🎁 To'lov: <b>Referral hisobidan</b>\n"
    )
    if extra_info:
        order_text += f"ℹ️ {extra_info}\n"
    order_text += "\n✅ Referral orqali to'landi — tasdiqlang yoki rad eting 👇"
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_message(admin_id, order_text, parse_mode="HTML",
                                   reply_markup=admin_decision_keyboard(user_id, order_id))
        except Exception as e:
            logger.error(e)
    await callback.message.edit_text(
        f"{E('check')} Buyurtma #{order_id} referral hisobingizdan to'landi!\n\n"
        f"💰 Qolgan balans: <b>{new_balance_text} so'm</b>\n\nTez orada admin tasdiqlanadi.",
        parse_mode="HTML",
    )
    await state.clear()
    await callback.answer()


@dp.message(OrderState.waiting_for_extra_info, F.text)
async def receive_extra_info(message: Message, state: FSMContext):
    data = await state.get_data()
    label_map = {
        "fc_id": "FC Mobile ID", "pubg_id": "PUBG Mobile ID",
        "stars_username": "Stars kimga", "gift_username_direct": "Gift kimga",
    }
    label = label_map.get(data.get("info_type"), "Qo'shimcha ma'lumot")
    await state.update_data(extra_info=f"{label}: {message.text.strip()}")
    item = {"name": data["item_name"], "price": data["item_price"]}
    price_text = f"{item['price']:,}".replace(",", " ")
    await state.set_state(OrderState.waiting_for_receipt)
    await message.answer(
        f"🛒 Buyurtma: {data['category_title']} — {item['name']}\n"
        f"💰 Narx: {price_text} so'm\n\nTo'lov usulini tanlang:",
        reply_markup=payment_keyboard(),
    )


@dp.message(OrderState.waiting_for_extra_info)
async def extra_info_wrong_type(message: Message):
    await message.answer("✍️ Iltimos, so'ralgan ma'lumotni matn ko'rinishida yozing.")


@dp.message(OrderState.waiting_for_receipt, F.photo)
async def receive_receipt(message: Message, state: FSMContext):
    data = await state.get_data()
    item_name = data.get("item_name")
    if not item_name:
        await message.answer("⚠️ Buyurtma topilmadi. /start bosib qaytadan boshlang.")
        await state.clear()
        return
    user        = message.from_user
    final_price = data.get("final_price", data.get("item_price", 0))
    order_id = db_save_order(user.id, user.username, user.full_name,
                             data.get("category_title", ""), item_name,
                             final_price, data.get("extra_info", ""), 0)
    # Promokodni aktivatsiya qilish
    if data.get("promo_code"):
        db_use_promo(data["promo_code"], user.id)
        if data.get("promo_type") == "bonus":
            db_add_referral_balance(user.id, data["promo_value"])
    price_text = f"{final_price:,}".replace(",", " ")
    order_text = (
        f"🆕 <b>Yangi buyurtma #{order_id}!</b>\n\n"
        f"👤 {user.full_name} (@{user.username or 'yo\'q'})\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"🛒 {data.get('category_title')} — {item_name}\n"
        f"💰 {price_text} so'm\n💳 To'lov: Karta\n"
    )
    if data.get("extra_info"):
        order_text += f"ℹ️ {data['extra_info']}\n"
    order_text += "\nChek rasmini tekshiring 👇"
    photo_id = message.photo[-1].file_id
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_photo(admin_id, photo_id, caption=order_text, parse_mode="HTML",
                                 reply_markup=admin_decision_keyboard(user.id, order_id))
        except Exception as e:
            logger.error(e)
    await message.answer(f"✅ Chekingiz qabul qilindi (Buyurtma #{order_id}).\nTez orada admin tasdiqlanadi.")
    await state.clear()


@dp.message(OrderState.waiting_for_receipt)
async def waiting_wrong_content(message: Message):
    await message.answer("📸 Iltimos, to'lov chekining rasmini (screenshot) yuboring.")


# ============================================
# AKKAUNT BOZORI — asosiy menyu
# ============================================
@dp.callback_query(F.data == "acc_market")
async def acc_market(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    user = callback.from_user
    username_part = f"@{user.username}" if user.username else f"ID: {user.id}"

    # Sotish uchun admin URL
    prefilled_sell = (
        f"Salom! O'yin akkauntimni sotmoqchiman.\n\n"
        f"Foydalanuvchi: {user.full_name} ({username_part})"
    )
    sell_url = (
        f"https://t.me/{ADMIN_CONTACT_USERNAME.lstrip('@')}"
        f"?text={urllib.parse.quote(prefilled_sell)}"
    )

    await callback.message.edit_text(
        f"{E('market')} <b>Akkaunt bozori</b>\n\n"
        f"Akkaunt sotib olish yoki sotish uchun tanlang:",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🛒 Sotib olish", callback_data="acc_buy")],
            [InlineKeyboardButton(text="💰 Sotish (admin orqali)", url=sell_url)],
            [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="back_to_menu")],
        ]),
    )
    await callback.answer()


# ============================================
# SOTIB OLISH — o'yin tanlash
# ============================================
@dp.callback_query(F.data == "acc_buy")
async def acc_buy_game(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text(
        f"{E('market')} <b>Qaysi o'yin akkauntini sotib olmoqchisiz?</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⚽ FC Mobile",   callback_data="acc_game:fc")],
            [InlineKeyboardButton(text="🎮 PUBG Mobile", callback_data="acc_game:pubg")],
            [InlineKeyboardButton(text="⬅️ Orqaga",      callback_data="acc_market")],
        ]),
    )
    await callback.answer()


# ── FC Mobile: OVR tanlash ─────────────────────────────────────────────────
@dp.callback_query(F.data == "acc_game:fc")
async def acc_fc_ovr(callback: CallbackQuery, state: FSMContext):
    buttons = [
        [InlineKeyboardButton(text=f"⭐ {ovr} OVR", callback_data=f"fc_ovr:{ovr}")]
        for ovr in FC_OVR_LIST
    ]
    buttons.append([InlineKeyboardButton(text="⬅️ Orqaga", callback_data="acc_buy")])
    await callback.message.edit_text(
        "⚽ <b>FC Mobile — OVR tanlang:</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons),
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("fc_ovr:"))
async def acc_fc_list(callback: CallbackQuery, state: FSMContext):
    ovr = int(callback.data.split(":")[1])
    accounts = db_get_fc_accounts(ovr)
    await state.update_data(fc_ovr=ovr)

    if not accounts:
        await callback.answer(f"❌ Hozircha {ovr} OVR akkaunt mavjud emas.", show_alert=True)
        return

    await callback.message.edit_text(
        f"⚽ <b>FC Mobile — {ovr} OVR akkauntlar:</b>\n\n"
        f"Quyidagilardan birini tanlang 👇",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text=f"#{a[0]} | {a[1]} — {a[3]:,} so'm".replace(",", " "),
                callback_data=f"acc_view:{a[0]}"
            )] for a in accounts
        ] + [[InlineKeyboardButton(text="⬅️ Orqaga", callback_data="acc_game:fc")]]),
    )
    await callback.answer()


# ── PUBG Mobile: kolleksiya soni kiritish ─────────────────────────────────
@dp.callback_query(F.data == "acc_game:pubg")
async def acc_pubg_coll_input(callback: CallbackQuery, state: FSMContext):
    await state.set_state(AccBuyState.pubg_coll_input)
    await callback.message.edit_text(
        f"🎮 <b>PUBG Mobile</b>\n\n"
        f"Akkauntning <b>kolleksiya sonini</b> yozing ({PUBG_COLL_MIN}–{PUBG_COLL_MAX}):",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="acc_buy")]
        ]),
    )
    await callback.answer()


@dp.message(AccBuyState.pubg_coll_input, F.text)
async def acc_pubg_coll_received(message: Message, state: FSMContext):
    try:
        coll = int(message.text.strip())
    except ValueError:
        await message.answer(f"❌ Faqat raqam yozing ({PUBG_COLL_MIN}–{PUBG_COLL_MAX}):")
        return

    if not (PUBG_COLL_MIN <= coll <= PUBG_COLL_MAX):
        await message.answer(
            f"❌ Bunday akkaunt yo'q.\n"
            f"Kolleksiya soni {PUBG_COLL_MIN} dan {PUBG_COLL_MAX} gacha bo'lishi kerak:"
        )
        return

    await state.update_data(pubg_coll=coll)
    await state.set_state(AccBuyState.pubg_level_input)
    await message.answer(
        f"✅ Kolleksiya: <b>{coll}</b>\n\n"
        f"Akkauntning <b>level sonini</b> yozing ({PUBG_LEVEL_MIN}–{PUBG_LEVEL_MAX}):",
        parse_mode="HTML",
    )


@dp.message(AccBuyState.pubg_level_input, F.text)
async def acc_pubg_level_received(message: Message, state: FSMContext):
    try:
        level = int(message.text.strip())
    except ValueError:
        await message.answer(f"❌ Faqat raqam yozing ({PUBG_LEVEL_MIN}–{PUBG_LEVEL_MAX}):")
        return

    if not (PUBG_LEVEL_MIN <= level <= PUBG_LEVEL_MAX):
        await message.answer(
            f"❌ Bunday akkaunt yo'q.\n"
            f"Level {PUBG_LEVEL_MIN} dan {PUBG_LEVEL_MAX} gacha bo'lishi kerak:"
        )
        return

    data = await state.get_data()
    coll = data.get("pubg_coll")
    accounts = db_get_pubg_accounts(level, coll)

    if not accounts:
        await message.answer(
            f"❌ Level <b>{level}</b>, kolleksiya <b>{coll}</b> bo'lgan akkaunt hozircha mavjud emas.\n\n"
            f"Boshqa parametrlarni sinab ko'ring yoki keyinroq qaytib keling.",
            parse_mode="HTML",
        )
        await state.clear()
        return

    await state.update_data(pubg_level=level)
    await message.answer(
        f"🎮 <b>PUBG Mobile — Level: {level} | Kolleksiya: {coll}</b>\n\nQuyidagilardan birini tanlang 👇",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text=f"#{a[0]} | {a[1]} — {a[3]:,} so'm".replace(",", " "),
                callback_data=f"acc_view:{a[0]}"
            )] for a in accounts
        ] + [[InlineKeyboardButton(text="⬅️ Orqaga", callback_data="acc_game:pubg")]]),
    )


# ── Akkaunt ko'rish va sotib olish ─────────────────────────────────────────
@dp.callback_query(F.data.startswith("acc_view:"))
async def acc_view(callback: CallbackQuery, state: FSMContext):
    acc_id = int(callback.data.split(":")[1])
    acc = db_get_account(acc_id)
    if not acc:
        await callback.answer("❌ Akkaunt topilmadi yoki sotilgan.", show_alert=True)
        return
    # acc = (id, game, title, description, price, ovr, rank, coll_rank,
    #         media_id, media_type, status, created_at)
    _, game, title, description, price, ovr, rank, coll_rank, media_id, media_type, status, created_at = acc

    if status != "available":
        await callback.answer("❌ Bu akkaunt allaqachon sotilgan.", show_alert=True)
        return

    price_text = f"{price:,}".replace(",", " ")
    if game == "fc":
        info = f"⭐ OVR: {ovr}"
    else:
        info = f"🎮 Level: {rank} | 🎖 Kolleksiya: {coll_rank}"

    caption = (
        f"🆔 Akkaunt #{acc_id}\n"
        f"📌 {title}\n"
        f"{info}\n"
        f"📝 {description or '—'}\n"
        f"💰 Narx: <b>{price_text} so'm</b>"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💳 Sotib olish — {price_text} so'm", callback_data=f"acc_buy_now:{acc_id}")],
        [InlineKeyboardButton(text="⬅️ Orqaga", callback_data="acc_buy")],
    ])

    await state.update_data(viewing_acc_id=acc_id)

    try:
        if media_type == "video":
            await callback.message.delete()
            await bot.send_video(
                chat_id=callback.from_user.id,
                video=media_id,
                caption=caption,
                parse_mode="HTML",
                reply_markup=kb,
            )
        else:
            await callback.message.delete()
            await bot.send_photo(
                chat_id=callback.from_user.id,
                photo=media_id,
                caption=caption,
                parse_mode="HTML",
                reply_markup=kb,
            )
    except Exception:
        await callback.message.edit_text(caption, parse_mode="HTML", reply_markup=kb)

    await callback.answer()


@dp.callback_query(F.data.startswith("acc_buy_now:"))
async def acc_buy_now(callback: CallbackQuery, state: FSMContext):
    acc_id = int(callback.data.split(":")[1])
    acc = db_get_account(acc_id)
    if not acc or acc[10] != "available":
        await callback.answer("❌ Akkaunt allaqachon sotilgan yoki mavjud emas.", show_alert=True)
        return

    price = acc[4]
    price_text = f"{price:,}".replace(",", " ")
    await state.update_data(buying_acc_id=acc_id, buying_acc_price=price,
                            buying_acc_title=acc[2], buying_acc_game=acc[1])
    await state.set_state(AccBuyState.waiting_receipt)

    try:
        await callback.message.edit_caption(
            caption=f"💳 To'lovni quyidagi kartaga o'tkazing:\n"
                    f"<code>{CARD_NUMBER}</code>\n"
                    f"👤 Karta egasi: {CARD_OWNER}\n\n"
                    f"💰 To'lov miqdori: <b>{price_text} so'm</b>\n\n"
                    f"✅ To'lovni amalga oshirgach, chekni (screenshot) shu yerga rasm qilib yuboring.",
            parse_mode="HTML",
        )
    except Exception:
        await callback.message.edit_text(
            f"💳 To'lovni quyidagi kartaga o'tkazing:\n"
            f"<code>{CARD_NUMBER}</code>\n"
            f"👤 Karta egasi: {CARD_OWNER}\n\n"
            f"💰 To'lov miqdori: <b>{price_text} so'm</b>\n\n"
            f"✅ To'lovni amalga oshirgach, chekni (screenshot) shu yerga rasm qilib yuboring.",
            parse_mode="HTML",
        )
    await callback.answer()


@dp.message(AccBuyState.waiting_receipt, F.photo)
async def acc_receive_receipt(message: Message, state: FSMContext):
    data = await state.get_data()
    acc_id = data.get("buying_acc_id")
    price  = data.get("buying_acc_price", 0)
    title  = data.get("buying_acc_title", "")
    game   = data.get("buying_acc_game", "")

    user = message.from_user
    username_part = f"@{user.username}" if user.username else "username yo'q"
    price_text = f"{price:,}".replace(",", " ")
    game_name  = "⚽ FC Mobile" if game == "fc" else "🎮 PUBG Mobile"

    order_id = db_save_order(
        user.id, user.username, user.full_name,
        f"Akkaunt bozori ({game_name})", f"#{acc_id} — {title}",
        price, "", 0
    )

    order_text = (
        f"🆕 <b>Akkaunt buyurtmasi #{order_id}!</b>\n\n"
        f"👤 {user.full_name} ({username_part})\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"🎮 {game_name}\n"
        f"📦 Akkaunt #{acc_id}: {title}\n"
        f"💰 Narx: {price_text} so'm\n\n"
        f"Chekni tekshiring va tasdiqlang 👇"
    )

    photo_id = message.photo[-1].file_id
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_photo(
                admin_id, photo_id, caption=order_text, parse_mode="HTML",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
                    InlineKeyboardButton(text="✅ Tasdiqlash", callback_data=f"acc_approve:{user.id}:{order_id}:{acc_id}"),
                    InlineKeyboardButton(text="❌ Soxta chek", callback_data=f"acc_reject:{user.id}:{order_id}"),
                ]]),
            )
        except Exception as e:
            logger.error(e)

    await message.answer(
        f"✅ Chekingiz qabul qilindi (Buyurtma #{order_id}).\n"
        f"Admin tekshirib, login/parolni yuboradi. Kuting! 🙏"
    )
    await state.clear()


@dp.message(AccBuyState.waiting_receipt)
async def acc_waiting_wrong(message: Message):
    await message.answer("📸 Iltimos, to'lov chekining rasmini (screenshot) yuboring.")


# ── Admin: akk buyurtma tasdiqlash/rad etish ───────────────────────────────
@dp.callback_query(F.data.startswith("acc_approve:"))
async def acc_approve(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Faqat admin!", show_alert=True)
        return
    parts    = callback.data.split(":")
    user_id  = int(parts[1])
    order_id = int(parts[2])
    acc_id   = int(parts[3])

    db_update_order_status(order_id, "approved")
    db_mark_account_sold(acc_id)

    try:
        await bot.send_message(
            user_id,
            f"✅ #{order_id} akkaunt buyurtmangiz tasdiqlandi!\n\n"
            f"Login va parolni tez orada admin yuboradi. Kuting! 🙏"
        )
    except Exception as e:
        logger.error(e)

    try:
        await callback.message.edit_caption(
            caption=callback.message.caption + f"\n\n✅ <b>TASDIQLANDI</b> | Akkaunt #{acc_id} sotildi",
            parse_mode="HTML",
        )
    except Exception:
        pass
    await callback.answer("Tasdiqlandi ✅")


@dp.callback_query(F.data.startswith("acc_reject:"))
async def acc_reject(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Faqat admin!", show_alert=True)
        return
    parts    = callback.data.split(":")
    user_id  = int(parts[1])
    order_id = int(parts[2])

    db_update_order_status(order_id, "rejected")

    try:
        await bot.send_message(
            user_id,
            f"❌ #{order_id} akkaunt buyurtmangiz rad etildi.\n"
            f"Soxta chek yuborildi yoki to'lov tasdiqlanmadi."
        )
    except Exception as e:
        logger.error(e)

    try:
        await callback.message.edit_caption(
            caption=callback.message.caption + "\n\n❌ <b>RAD ETILDI</b>",
            parse_mode="HTML",
        )
    except Exception:
        pass
    await callback.answer("Rad etildi ❌")


# ============================================
# ADMIN: Akkaunt qo'shish — /addacc
# ============================================
@dp.message(Command("addacc"))
async def admin_add_acc_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(AdminState.add_acc_game)
    await message.answer(
        "🎮 <b>Yangi akkaunt qo'shish</b>\n\nQaysi o'yin?",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⚽ FC Mobile",   callback_data="adm_game:fc")],
            [InlineKeyboardButton(text="🎮 PUBG Mobile", callback_data="adm_game:pubg")],
            [InlineKeyboardButton(text="❌ Bekor",       callback_data="adm_cancel")],
        ]),
    )


@dp.callback_query(F.data == "adm_cancel")
async def adm_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Akkaunt qo'shish bekor qilindi.")
    await callback.answer()


@dp.callback_query(F.data.startswith("adm_game:"), AdminState.add_acc_game)
async def adm_set_game(callback: CallbackQuery, state: FSMContext):
    game = callback.data.split(":")[1]
    await state.update_data(game=game)

    if game == "fc":
        await state.set_state(AdminState.add_acc_ovr)
        buttons = [
            [InlineKeyboardButton(text=f"{ovr} OVR", callback_data=f"adm_ovr:{ovr}")]
            for ovr in FC_OVR_LIST
        ]
        buttons.append([InlineKeyboardButton(text="❌ Bekor", callback_data="adm_cancel")])
        await callback.message.edit_text(
            "⚽ OVR ni tanlang:", reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
        )
    else:
        await state.set_state(AdminState.add_acc_rank)
        await callback.message.edit_text(
            f"🎮 PUBG akkaunt <b>levelini</b> yozing ({PUBG_LEVEL_MIN}–{PUBG_LEVEL_MAX}):",
            parse_mode="HTML",
        )
    await callback.answer()


@dp.callback_query(F.data.startswith("adm_ovr:"), AdminState.add_acc_ovr)
async def adm_set_ovr(callback: CallbackQuery, state: FSMContext):
    ovr = int(callback.data.split(":")[1])
    await state.update_data(ovr=ovr)
    await state.set_state(AdminState.add_acc_title)
    await callback.message.edit_text(f"✅ OVR: {ovr}\n\nEndi akkaunt <b>sarlavhasini</b> yozing:")
    await callback.answer()


@dp.message(AdminState.add_acc_rank, F.text)
async def adm_set_rank(message: Message, state: FSMContext):
    try:
        level = int(message.text.strip())
    except ValueError:
        await message.answer(f"❌ Faqat raqam yozing ({PUBG_LEVEL_MIN}–{PUBG_LEVEL_MAX}):")
        return
    if not (PUBG_LEVEL_MIN <= level <= PUBG_LEVEL_MAX):
        await message.answer(f"❌ Level {PUBG_LEVEL_MIN}–{PUBG_LEVEL_MAX} oralig'ida bo'lishi kerak:")
        return
    await state.update_data(rank=str(level))
    await state.set_state(AdminState.add_acc_coll)
    await message.answer(
        f"✅ Level: {level}\n\n"
        f"Kolleksiya sonini yozing ({PUBG_COLL_MIN}–{PUBG_COLL_MAX}):",
        parse_mode="HTML",
    )


@dp.message(AdminState.add_acc_coll, F.text)
async def adm_set_coll(message: Message, state: FSMContext):
    try:
        coll = int(message.text.strip())
    except ValueError:
        await message.answer(f"❌ Faqat raqam yozing ({PUBG_COLL_MIN}–{PUBG_COLL_MAX}):")
        return
    if not (PUBG_COLL_MIN <= coll <= PUBG_COLL_MAX):
        await message.answer(f"❌ Kolleksiya {PUBG_COLL_MIN}–{PUBG_COLL_MAX} oralig'ida bo'lishi kerak:")
        return
    await state.update_data(coll_rank=str(coll))
    await state.set_state(AdminState.add_acc_title)
    await message.answer(
        f"✅ Kolleksiya: {coll}\n\nEndi akkaunt <b>sarlavhasini</b> yozing:",
        parse_mode="HTML",
    )


@dp.message(AdminState.add_acc_title, F.text)
async def adm_set_title(message: Message, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await state.set_state(AdminState.add_acc_desc)
    await message.answer("📝 Akkaunt <b>tavsifini</b> yozing (nima bor, qanday narsalar va h.k.):\n(O'tkazib yuborish uchun — yozing)", parse_mode="HTML")


@dp.message(AdminState.add_acc_desc, F.text)
async def adm_set_desc(message: Message, state: FSMContext):
    await state.update_data(description=message.text.strip())
    await state.set_state(AdminState.add_acc_price)
    await message.answer("💰 Akkaunt <b>narxini</b> yozing (faqat raqam, masalan: 500000):", parse_mode="HTML")


@dp.message(AdminState.add_acc_price, F.text)
async def adm_set_price(message: Message, state: FSMContext):
    try:
        price = int(message.text.strip().replace(" ", "").replace(",", ""))
        if price <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Noto'g'ri narx. Faqat musbat raqam yozing:")
        return
    await state.update_data(price=price)
    await state.set_state(AdminState.add_acc_media)
    data = await state.get_data()
    if data.get("game") == "fc":
        await message.answer("📸 Akkaunt <b>rasmini</b> yuboring:", parse_mode="HTML")
    else:
        await message.answer("🎬 Akkaunt <b>videosini</b> yuboring:", parse_mode="HTML")


@dp.message(AdminState.add_acc_media)
async def adm_set_media(message: Message, state: FSMContext):
    data = await state.get_data()
    game = data.get("game")

    if game == "fc" and message.photo:
        media_id   = message.photo[-1].file_id
        media_type = "photo"
    elif game == "pubg" and message.video:
        media_id   = message.video.file_id
        media_type = "video"
    else:
        if game == "fc":
            await message.answer("❌ Iltimos, rasm yuboring (FC Mobile uchun).")
        else:
            await message.answer("❌ Iltimos, video yuboring (PUBG Mobile uchun).")
        return

    acc_id = db_add_account(
        game=game,
        title=data["title"],
        description=data.get("description", ""),
        price=data["price"],
        media_id=media_id,
        media_type=media_type,
        ovr=data.get("ovr"),
        rank=data.get("rank"),
        coll_rank=data.get("coll_rank"),
    )

    price_text = f"{data['price']:,}".replace(",", " ")
    await state.clear()

    if game == "fc":
        extra = f"OVR: {data.get('ovr')}"
    else:
        extra = f"Daraja: {data.get('rank')} | Kolleksiya: {data.get('coll_rank')}"

    await message.answer(
        f"✅ <b>Akkaunt #{acc_id} qo'shildi!</b>\n\n"
        f"🎮 O'yin: {'⚽ FC Mobile' if game == 'fc' else '🎮 PUBG Mobile'}\n"
        f"📌 {data['title']}\n"
        f"📊 {extra}\n"
        f"💰 {price_text} so'm\n\n"
        f"Akkaunt bozorda ko'rinmoqda.",
        parse_mode="HTML",
    )


# ── Admin: akkauntlar ro'yxati ─────────────────────────────────────────────
@dp.message(Command("accs"))
async def admin_list_accs(message: Message):
    if not is_admin(message.from_user.id):
        return
    accounts = db_get_all_accounts()
    if not accounts:
        await message.answer("📭 Hozircha akkauntlar yo'q.")
        return
    text = "📦 <b>Barcha akkauntlar:</b>\n\n"
    for a in accounts:
        acc_id, game, title, price, ovr, rank, coll_rank, status = a
        game_name = "⚽ FC" if game == "fc" else "🎮 PUBG"
        price_text = f"{price:,}".replace(",", " ")
        if game == "fc":
            extra = f"OVR: {ovr}"
        else:
            extra = f"Level: {rank} | Koll: {coll_rank}"
        status_icon = "🟢" if status == "available" else "🔴"
        text += f"{status_icon} <b>#{acc_id}</b> {game_name} | {title} | {extra} | {price_text} so'm\n"
    text += "\nO'chirish: <code>/delacc [ID]</code>"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("delacc"))
async def admin_del_acc(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Ishlatish: <code>/delacc [akkaunt_ID]</code>", parse_mode="HTML")
        return
    try:
        acc_id = int(parts[1])
    except ValueError:
        await message.answer("❌ Noto'g'ri ID.")
        return
    acc = db_get_account(acc_id)
    if not acc:
        await message.answer(f"❌ #{acc_id} akkaunt topilmadi.")
        return
    db_delete_account(acc_id)
    await message.answer(f"✅ Akkaunt #{acc_id} o'chirildi.")


# ============================================
# ADMIN: Umumiy tasdiqlash/rad etish
# ============================================
@dp.callback_query(F.data.startswith("delivered:"))
async def order_delivered(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Faqat admin!", show_alert=True)
        return
    parts    = callback.data.split(":")
    user_id  = int(parts[1])
    order_id = int(parts[2])

    db_update_order_status(order_id, "approved")

    # Foydalanuvchiga xabar + baho so'rash
    rating_kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="⭐",     callback_data=f"rate:{order_id}:1"),
            InlineKeyboardButton(text="⭐⭐",   callback_data=f"rate:{order_id}:2"),
            InlineKeyboardButton(text="⭐⭐⭐", callback_data=f"rate:{order_id}:3"),
        ],
        [
            InlineKeyboardButton(text="⭐⭐⭐⭐",   callback_data=f"rate:{order_id}:4"),
            InlineKeyboardButton(text="⭐⭐⭐⭐⭐", callback_data=f"rate:{order_id}:5"),
        ],
    ])

    try:
        await bot.send_message(
            user_id,
            f"📦 #{order_id} buyurtmangiz yuborildi!\n\n"
            f"Xizmatimizni baholang 👇",
            reply_markup=rating_kb,
        )
    except Exception as e:
        logger.error(e)

    # Admin xabarini yangilash
    try:
        await callback.message.edit_caption(
            caption=callback.message.caption + "\n\n📦 <b>YUBORILDI</b>",
            parse_mode="HTML",
        )
    except Exception:
        try:
            await callback.message.edit_text(
                callback.message.text + "\n\n📦 <b>YUBORILDI</b>",
                parse_mode="HTML",
            )
        except Exception:
            pass
    await callback.answer("Yuborildi deb belgilandi 📦")


@dp.callback_query(F.data.startswith("rate:"))
async def save_rating(callback: CallbackQuery):
    parts    = callback.data.split(":")
    order_id = int(parts[1])
    stars    = int(parts[2])
    user_id  = callback.from_user.id

    db_save_rating(order_id, user_id, stars)

    stars_text = "⭐" * stars
    await callback.message.edit_text(
        f"✅ Bahoyingiz qabul qilindi: {stars_text}\n\nRahmat! 🙏"
    )
    await callback.answer()


@dp.callback_query(F.data.startswith("approve:"))
async def approve_order(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Faqat admin!", show_alert=True)
        return
    parts    = callback.data.split(":")
    user_id  = int(parts[1])
    order_id = int(parts[2])
    db_update_order_status(order_id, "approved")
    try:
        await bot.send_message(user_id,
            f"✅ #{order_id} buyurtmangiz tasdiqlandi!\nTez orada yetkazib beriladi. Rahmat! 🙏")
    except Exception as e:
        logger.error(e)
    try:
        await callback.message.edit_caption(
            caption=callback.message.caption + "\n\n✅ <b>TASDIQLANDI</b>", parse_mode="HTML")
    except Exception:
        try:
            await callback.message.edit_text(
                callback.message.text + "\n\n✅ <b>TASDIQLANDI</b>", parse_mode="HTML")
        except Exception:
            pass
    await callback.answer("Tasdiqlandi ✅")


@dp.callback_query(F.data.startswith("reject:"))
async def reject_order(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Faqat admin!", show_alert=True)
        return
    parts    = callback.data.split(":")
    user_id  = int(parts[1])
    order_id = int(parts[2])
    db_update_order_status(order_id, "rejected")
    try:
        await bot.send_message(user_id,
            f"❌ #{order_id} buyurtmangiz rad etildi.\nSoxta chek yoki to'lov tasdiqlanmadi.")
    except Exception as e:
        logger.error(e)
    try:
        await callback.message.edit_caption(
            caption=callback.message.caption + "\n\n❌ <b>RAD ETILDI</b>", parse_mode="HTML")
    except Exception:
        try:
            await callback.message.edit_text(
                callback.message.text + "\n\n❌ <b>RAD ETILDI</b>", parse_mode="HTML")
        except Exception:
            pass
    await callback.answer("Rad etildi ❌")


# ============================================
# ADMIN: Statistika
# ============================================
@dp.message(Command("stats"))
async def admin_stats(message: Message):
    if not is_admin(message.from_user.id):
        return
    s = db_get_stats()
    total_sum_text = f"{s['total_sum']:,}".replace(",", " ")
    top_key  = s["top_category"]
    top_name = PRICES.get(top_key, {}).get("title", top_key) if top_key != "—" else "—"
    avg_rating, rating_count = db_get_avg_rating()
    stars_text = "⭐" * round(avg_rating) if avg_rating else "—"

    await message.answer(
        f"{E('stat')} <b>Bot statistikasi</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{s['total_users']}</b>\n"
        f"📦 Jami buyurtmalar: <b>{s['total_orders']}</b>\n"
        f"  ✅ Tasdiqlangan: <b>{s['approved']}</b>\n"
        f"  ❌ Rad etilgan: <b>{s['rejected']}</b>\n"
        f"  ⏳ Kutilmoqda: <b>{s['pending']}</b>\n\n"
        f"💰 Jami tushum: <b>{total_sum_text} so'm</b>\n"
        f"🏆 Eng ko'p sotilgan: <b>{top_name}</b>\n"
        f"🎮 Akkaunt bozorida mavjud: <b>{s['acc_count']} ta</b>\n\n"
        f"⭐ O'rtacha reyting: <b>{avg_rating} {stars_text}</b> ({rating_count} ta baho)",
        parse_mode="HTML",
    )


# ============================================
# ADMIN: Referral reset
# ============================================
@dp.message(Command("reset_ref"))
async def admin_reset_ref_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(AdminState.reset_referral_waiting)
    await message.answer(
        "👤 Referral balansini 0 qilmoqchi bo'lgan foydalanuvchining\n"
        "<b>Telegram username</b>ini yozing (masalan: @username):\n\nBekor qilish: /cancel",
        parse_mode="HTML",
    )


@dp.message(AdminState.reset_referral_waiting, F.text)
async def admin_reset_ref_do(message: Message, state: FSMContext):
    username = message.text.strip().lstrip("@")
    success, ref_count = db_reset_referral_by_username(username)
    await state.clear()
    if success:
        await message.answer(
            f"✅ <b>@{username}</b> foydalanuvchisining:\n"
            f"• Referral balansi → 0 so'm\n"
            f"• Taklif qilganlar soni → 0 ({ref_count} ta taklif bekor qilindi)",
            parse_mode="HTML",
        )
    else:
        await message.answer(
            f"❌ <b>@{username}</b> bazada topilmadi.\nFoydalanuvchi /start bosmagan bo'lishi mumkin.",
            parse_mode="HTML",
        )


# ============================================
# ADMIN: Broadcast
# ============================================
@dp.message(Command("broadcast"))
async def broadcast_start(message: Message, state: FSMContext):
    if not is_admin(message.from_user.id):
        return
    await state.set_state(BroadcastState.waiting_for_message)
    await message.answer(
        "📢 <b>Ommaviy xabar yuborish</b>\n\nXabarni yozing (matn yoki rasm).\nBekor: /cancel",
        parse_mode="HTML",
    )


@dp.message(Command("cancel"))
async def cancel_any(message: Message, state: FSMContext):
    if await state.get_state():
        await state.clear()
        await message.answer("❌ Bekor qilindi.")
    else:
        await message.answer("Hozir bekor qilinadigan jarayon yo'q.")


@dp.message(BroadcastState.waiting_for_message)
async def broadcast_preview(message: Message, state: FSMContext):
    if message.photo:
        await state.update_data(msg_type="photo", file_id=message.photo[-1].file_id,
                                caption=message.caption or "")
    elif message.text:
        await state.update_data(msg_type="text", text=message.text)
    else:
        await message.answer("⚠️ Faqat matn yoki rasm yuboring.")
        return
    await state.set_state(BroadcastState.confirm)
    await message.answer(
        "👆 Xabar barcha foydalanuvchilarga yuboriladi. Tasdiqlaysizmi?",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ Ha, yuborish", callback_data="bc_confirm"),
            InlineKeyboardButton(text="❌ Bekor",        callback_data="bc_cancel"),
        ]]),
    )


@dp.callback_query(F.data == "bc_cancel")
async def broadcast_cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_text("❌ Broadcast bekor qilindi.")
    await callback.answer()


@dp.callback_query(F.data == "bc_confirm")
async def broadcast_send(callback: CallbackQuery, state: FSMContext):
    if not is_admin(callback.from_user.id):
        await callback.answer("Faqat admin!", show_alert=True)
        return
    data = await state.get_data()
    await state.clear()
    user_ids = db_get_all_user_ids()
    sent = failed = 0
    status_msg = await callback.message.edit_text(f"⏳ Yuborilmoqda... 0 / {len(user_ids)}")
    for i, uid in enumerate(user_ids, 1):
        try:
            if data["msg_type"] == "photo":
                await bot.send_photo(uid, data["file_id"], caption=data.get("caption", ""), parse_mode="HTML")
            else:
                await bot.send_message(uid, data["text"], parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
        if i % 20 == 0:
            try:
                await status_msg.edit_text(f"⏳ Yuborilmoqda... {i} / {len(user_ids)}")
            except Exception:
                pass
        await asyncio.sleep(0.05)
    await status_msg.edit_text(f"✅ Broadcast yakunlandi!\n📤 Yuborildi: {sent}\n❌ Xatolik: {failed}")
    await callback.answer()


# ============================================
# ADMIN: Yordam
# ============================================

# ============================================
# ADMIN: Promokod boshqaruvi
# ============================================
@dp.message(Command("addpromo"))
async def admin_add_promo(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    # /addpromo KOD LIMIT discount 15
    # /addpromo KOD LIMIT bonus 5000
    if len(parts) != 5:
        await message.answer(
            "❌ To'g'ri format:\n"
            "<code>/addpromo KOD LIMIT discount FOIZ</code>\n"
            "<code>/addpromo KOD LIMIT bonus SUMMA</code>\n\n"
            "Masalan:\n"
            "<code>/addpromo ZXL1P 10 discount 15</code> — 15% chegirma, 10 ta limit\n"
            "<code>/addpromo BONUS50 5 bonus 5000</code> — 5000 so'm bonus, 5 ta limit",
            parse_mode="HTML",
        )
        return

    _, code, limit_str, reward_type, value_str = parts
    code = code.upper()

    if reward_type not in ("discount", "bonus"):
        await message.answer("❌ Sovg'a turi: <code>discount</code> yoki <code>bonus</code>", parse_mode="HTML")
        return

    try:
        limit = int(limit_str)
        value = int(value_str)
        if limit <= 0 or value <= 0:
            raise ValueError
    except ValueError:
        await message.answer("❌ Limit va qiymat musbat raqam bo'lishi kerak.")
        return

    if reward_type == "discount" and not (1 <= value <= 100):
        await message.answer("❌ Chegirma foizi 1 dan 100 gacha bo'lishi kerak.")
        return

    ok = db_add_promo(code, reward_type, value, limit)
    if ok:
        if reward_type == "discount":
            reward_text = f"{value}% chegirma"
        else:
            reward_text = f"{value:,} so'm referral bonus".replace(",", " ")
        await message.answer(
            f"✅ Promokod qo'shildi!\n\n"
            f"🎫 Kod: <code>{code}</code>\n"
            f"🎁 Sovg'a: {reward_text}\n"
            f"🔢 Limit: {limit} ta",
            parse_mode="HTML",
        )
    else:
        await message.answer(f"❌ <code>{code}</code> kodi allaqachon mavjud.", parse_mode="HTML")


@dp.message(Command("promos"))
async def admin_list_promos(message: Message):
    if not is_admin(message.from_user.id):
        return
    promos = db_get_all_promos()
    if not promos:
        await message.answer("📭 Hozircha promokodlar yo'q.")
        return
    text = "🎫 <b>Barcha promokodlar:</b>\n\n"
    for p in promos:
        code, reward_type, reward_value, max_uses, used_count, created_at = p
        if reward_type == "discount":
            reward_text = f"{reward_value}% chegirma"
        else:
            reward_text = f"{reward_value:,} so'm bonus".replace(",", " ")
        status = "🟢" if used_count < max_uses else "🔴"
        text += (
            f"{status} <code>{code}</code> — {reward_text}\n"
            f"   Ishlatilgan: {used_count}/{max_uses} | {created_at}\n"
        )
    text += "\nO'chirish: <code>/delpromo KOD</code>"
    await message.answer(text, parse_mode="HTML")


@dp.message(Command("delpromo"))
async def admin_del_promo(message: Message):
    if not is_admin(message.from_user.id):
        return
    parts = message.text.split()
    if len(parts) < 2:
        await message.answer("Ishlatish: <code>/delpromo KOD</code>", parse_mode="HTML")
        return
    code = parts[1].upper()
    ok = db_delete_promo(code)
    if ok:
        await message.answer(f"✅ <code>{code}</code> promokodi o'chirildi.", parse_mode="HTML")
    else:
        await message.answer(f"❌ <code>{code}</code> topilmadi.", parse_mode="HTML")


@dp.message(Command("admin"))
async def admin_help(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer(
        "🔧 <b>Admin buyruqlari:</b>\n\n"
        "<b>Umumiy:</b>\n"
        "/stats — Bot statistikasi\n"
        "/broadcast — Ommaviy xabar\n"
        "/reset_ref — Referral balansni 0 qilish\n"
        "/cancel — Jarayonni bekor qilish\n\n"
        "<b>Akkaunt bozori:</b>\n"
        "/addacc — Yangi akkaunt qo'shish\n"
        "/accs — Barcha akkauntlar ro'yxati\n"
        "/delacc [ID] — Akkauntni o'chirish\n\n"
        "<b>Promokodlar:</b>\n"
        "/addpromo KOD LIMIT discount FOIZ\n"
        "/addpromo KOD LIMIT bonus SUMMA\n"
        "/promos — Barcha promokodlar\n"
        "/delpromo KOD — Promokodni o'chirish\n\n"
        "/admin — Ushbu yordam",
        parse_mode="HTML",
    )


# ============================================
# ISHGA TUSHIRISH
# ============================================
async def main():
    db_init()
    logger.info("Bot ishga tushmoqda...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
