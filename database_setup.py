import sqlite3

# Connect database
conn = sqlite3.connect('database/library.db')

# Create cursor
cursor = conn.cursor()

# Create users table
cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL
)
''')

# Insert default admin
cursor.execute('''
INSERT INTO users (username, password, role)
VALUES (?, ?, ?)
''', ('admin', 'admin123', 'Admin'))

# Insert default user
cursor.execute('''
INSERT INTO users (username, password, role)
VALUES (?, ?, ?)
''', ('user', 'user123', 'User'))

# Save changes
conn.commit()

print("Database and users created successfully ✅")

# Close connection
conn.close()