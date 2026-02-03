import sqlite3
conn = sqlite3.connect('spqes.db')

with open('sql_schema.sql', 'r') as f:
    sql_script = f.read()

conn.executescript(sql_script)
conn.close()

print("Database created successfully")
