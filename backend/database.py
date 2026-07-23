import sqlite3
import os

BASE_DIR = os.path.dirname(__file__)

DATABASE_FOLDER = os.path.join(BASE_DIR, "../database")

os.makedirs(DATABASE_FOLDER, exist_ok=True)

db_path = os.path.join(DATABASE_FOLDER, "users.db")

connection = sqlite3.connect(db_path)

cursor = connection.cursor()

cursor.execute("""

CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    email TEXT UNIQUE,

    password TEXT

)

""")

cursor.execute("""

CREATE TABLE IF NOT EXISTS adoptions(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    pet_id TEXT,

    pet_name TEXT,

    status TEXT,

    request_date TEXT

)

""")

connection.commit()

connection.close()

print("Database Created Successfully!")
