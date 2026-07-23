# import sqlite3
# import os

# BASE_DIR = os.path.dirname(__file__)

# DB = os.path.join(BASE_DIR, "../database/users.db")


# def signup(name, email, password):

#     conn = sqlite3.connect(DB)

#     cursor = conn.cursor()

#     try:

#         cursor.execute(

#             "INSERT INTO users(name,email,password) VALUES(?,?,?)",

#             (name, email, password)

#         )

#         conn.commit()

#         conn.close()

#         return True

#     except:

#         conn.close()

#         return False


# def login(email, password):

#     conn = sqlite3.connect(DB)

#     cursor = conn.cursor()

#     cursor.execute(

#         "SELECT * FROM users WHERE email=? AND password=?",

#         (email, password)

#     )

#     user = cursor.fetchone()

#     conn.close()

#     return user


# def adopt(user_id, pet_id, pet_name):

#     import sqlite3
#     import random
#     from datetime import datetime

#     conn = sqlite3.connect(DB)

#     cursor = conn.cursor()

#     request_id = "ADP" + str(random.randint(100000, 999999))

#     cursor.execute(

#         """
#         INSERT INTO adoptions
#         (user_id, pet_id, pet_name, status, request_date)

#         VALUES (?, ?, ?, ?, ?)
#         """,

#         (

#             user_id,

#             pet_id,

#             pet_name,

#             "Pending",

#             datetime.now().strftime("%d-%m-%Y")

#         )

#     )

#     conn.commit()

#     conn.close()

#     return request_id
