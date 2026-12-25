import aiosqlite
from datetime import datetime
from config import DATABASE_PATH

async def init_db():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER UNIQUE NOT NULL,
            full_name TEXT,
            username TEXT,
            language TEXT DEFAULT 'uz',
            joined_at TEXT NOT NULL,
            is_blocked INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS quiz_results(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER NOT NULL,
            score INTEGER NOT NULL,
            total_questions INTEGER NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS santa_groups(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_name TEXT NOT NULL,
            creator_id INTEGER NOT NULL,
            status TEXT DEFAULT 'open',
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS santa_members(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id INTEGER NOT NULL,
            telegram_id INTEGER NOT NULL,
            assigned_to INTEGER,
            UNIQUE(group_id, telegram_id)
        );
        CREATE TABLE IF NOT EXISTS greetings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            language TEXT NOT NULL,
            text TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS gift_ideas(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL,
            language TEXT NOT NULL,
            idea TEXT NOT NULL
        );
        """)
        await db.commit()

async def upsert_user(user, language=None):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("SELECT language FROM users WHERE telegram_id=?", (user.id,))
        row = await cur.fetchone()
        lang = language or (row[0] if row else "uz")
        await db.execute("""
            INSERT INTO users(telegram_id, full_name, username, language, joined_at)
            VALUES(?,?,?,?,?)
            ON CONFLICT(telegram_id) DO UPDATE SET
            full_name=excluded.full_name, username=excluded.username
        """, (user.id, user.full_name, user.username, lang, datetime.now().isoformat(timespec="seconds")))
        await db.commit()
        return lang

async def get_language(tg_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("SELECT language FROM users WHERE telegram_id=?", (tg_id,))
        row = await cur.fetchone()
        return row[0] if row else "uz"

async def set_language(tg_id, lang):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("UPDATE users SET language=? WHERE telegram_id=?", (lang, tg_id))
        await db.commit()

async def save_quiz_result(tg_id, score, total):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("INSERT INTO quiz_results(telegram_id,score,total_questions,created_at) VALUES(?,?,?,?)",
                         (tg_id, score, total, datetime.now().isoformat(timespec="seconds")))
        await db.commit()

async def get_user_counts():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        total = (await (await db.execute("SELECT COUNT(*) FROM users")).fetchone())[0]
        today = datetime.now().date().isoformat()
        today_count = (await (await db.execute("SELECT COUNT(*) FROM users WHERE substr(joined_at,1,10)=?", (today,))).fetchone())[0]
        blocked = (await (await db.execute("SELECT COUNT(*) FROM users WHERE is_blocked=1")).fetchone())[0]
        active = (await (await db.execute("SELECT COUNT(*) FROM users WHERE is_blocked=0")).fetchone())[0]
        return total, today_count, active, blocked

async def get_broadcast_users():
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("SELECT telegram_id FROM users WHERE is_blocked=0")
        return [r[0] for r in await cur.fetchall()]

async def set_blocked(tg_id, blocked=True):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute("UPDATE users SET is_blocked=? WHERE telegram_id=?", (int(blocked), tg_id))
        await db.commit()

async def add_santa_group(name, creator):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("INSERT INTO santa_groups(group_name,creator_id,created_at) VALUES(?,?,?)",
                               (name, creator, datetime.now().isoformat(timespec="seconds")))
        await db.commit()
        return cur.lastrowid

async def join_santa(group_id, tg_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        try:
            await db.execute("INSERT INTO santa_members(group_id,telegram_id) VALUES(?,?)", (group_id,tg_id))
            await db.commit()
            return True
        except aiosqlite.IntegrityError:
            return False

async def get_santa_group(group_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("SELECT id,group_name,creator_id,status FROM santa_groups WHERE id=?", (group_id,))
        return await cur.fetchone()

async def get_santa_members(group_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute("SELECT telegram_id FROM santa_members WHERE group_id=? ORDER BY id", (group_id,))
        return [r[0] for r in await cur.fetchall()]

async def save_santa_draw(group_id, pairs):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        for giver, receiver in pairs:
            await db.execute("UPDATE santa_members SET assigned_to=? WHERE group_id=? AND telegram_id=?",
                             (receiver, group_id, giver))
        await db.execute("UPDATE santa_groups SET status='drawn' WHERE id=?", (group_id,))
        await db.commit()

async def add_content(table, category, language, value):
    column = "text" if table == "greetings" else "idea"
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(f"INSERT INTO {table}(category,language,{column}) VALUES(?,?,?)",
                         (category, language, value))
        await db.commit()

async def list_content(table, limit=20):
    column = "text" if table == "greetings" else "idea"
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cur = await db.execute(f"SELECT id,category,language,{column} FROM {table} ORDER BY id DESC LIMIT ?", (limit,))
        return await cur.fetchall()

async def delete_content(table, item_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(f"DELETE FROM {table} WHERE id=?", (item_id,))
        await db.commit()
