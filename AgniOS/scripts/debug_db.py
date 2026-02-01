import sqlite3
import os

print(f"CWD: {os.getcwd()}")
if os.path.exists('data/agni_os.db'):
    print("agni_os.db exists")
    conn = sqlite3.connect('data/agni_os.db')
    cursor = conn.cursor()
    cursor.execute("SELECT id, username FROM user;")
    users = cursor.fetchall()
    print(f"Users: {users}")
    cursor.execute("SELECT id, username FROM user WHERE username='demo_iron'")
    user = cursor.fetchone()
    if user:
        print(f"Found User: {user}")
        cursor.execute(f"SELECT count(*) FROM meal WHERE user_id={user[0]}")
        print(f"Meals for {user[1]}: {cursor.fetchone()[0]}")
    conn.close()
else:
    print("agni_os.db NOT found")
