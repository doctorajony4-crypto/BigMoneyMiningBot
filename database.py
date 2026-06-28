import sqlite3

db = sqlite3.connect("bigmoney.db")
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY,
    balance REAL DEFAULT 0,
    miners INTEGER DEFAULT 0,
    last_bonus TEXT DEFAULT '',
    last_mining INTEGER DEFAULT 0,
    referrer INTEGER DEFAULT 0
)
""")
db.commit()


def add_user(user_id):
    cursor.execute(
        "INSERT OR IGNORE INTO users(user_id) VALUES(?)",
        (user_id,)
    )
    db.commit()


def get_balance(user_id):
    cursor.execute(
        "SELECT balance FROM users WHERE user_id=?",
        (user_id,)
    )
    result = cursor.fetchone()

    if result:
        return result[0]

    return 0

def get_miners(user_id):
    cursor.execute(
        "SELECT miners FROM users WHERE user_id=?",
        (user_id,)
    )
    result = cursor.fetchone()

    if result:
        return result[0]

    return 0


def buy_miner(user_id):
    cursor.execute(
        "UPDATE users SET miners = miners + 1 WHERE user_id=?",
        (user_id,)
    )
    db.commit()


def add_balance(user_id, amount):
    cursor.execute(
        "UPDATE users SET balance = balance + ? WHERE user_id=?",
        (amount, user_id)
    )
    db.commit()


def remove_balance(user_id, amount):
    cursor.execute(
        "UPDATE users SET balance = balance - ? WHERE user_id=?",
        (amount, user_id)
    )
    db.commit()


def user_exists(user_id):
    cursor.execute(
        "SELECT user_id FROM users WHERE user_id=?",
        (user_id,)
    )
    return cursor.fetchone() is not None


def get_last_bonus(user_id):
    cursor.execute(
        "SELECT last_bonus FROM users WHERE user_id=?",
        (user_id,)
    )
    result = cursor.fetchone()

    if result:
        return result[0]

    return ""


def set_last_bonus(user_id, date):
    cursor.execute(
        "UPDATE users SET last_bonus=? WHERE user_id=?",
        (date, user_id)
    )
    db.commit()


def get_last_mining(user_id):
    cursor.execute(
        "SELECT last_mining FROM users WHERE user_id=?",
        (user_id,)
    )
    result = cursor.fetchone()

    if result:
        return result[0]

    return 0


def set_last_mining(user_id, timestamp):
    cursor.execute(
        "UPDATE users SET last_mining=? WHERE user_id=?",
        (timestamp, user_id)
    )
    db.commit()


def set_referrer(user_id, referrer_id):
    cursor.execute(
        "UPDATE users SET referrer=? WHERE user_id=?",
        (referrer_id, user_id)
    )
    db.commit()


def get_referrer(user_id):
    cursor.execute(
        "SELECT referrer FROM users WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    if result:
        return result[0]

    return 0


def get_user_count():
    cursor.execute("SELECT COUNT(*) FROM users")
    result = cursor.fetchone()
    return result[0]


def get_all_users():
    cursor.execute("SELECT user_id FROM users")
    return cursor.fetchall()


def get_top_users():
    cursor.execute(
        """
        SELECT user_id, miners, balance
        FROM users
        ORDER BY miners DESC, balance DESC
        LIMIT 10
        """
    )
    return cursor.fetchall()


