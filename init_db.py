import sqlite3

connection = sqlite3.connect('database.db')

with open('schema.sql') as f:
    connection.executescript(f.read())

cur = connection.cursor()
cur.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ('admin', 'scrypt:32768:8:1$DUMMYHASH$dummy'))

connection.commit()
connection.close()
