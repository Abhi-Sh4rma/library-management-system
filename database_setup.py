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
# Create books table
cursor.execute('''
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    serial_no TEXT NOT NULL,
    type TEXT NOT NULL
)
''')

# Create transactions table
cursor.execute('''
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    title TEXT,
    author TEXT,
    issue_date TEXT,
    return_date TEXT,
    remarks TEXT
)
''')
# Create membership table
cursor.execute('''
CREATE TABLE IF NOT EXISTS memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,
    membership_type TEXT NOT NULL
)
''')
# Check admin exists
cursor.execute("SELECT * FROM users WHERE username='admin'")
admin_exists = cursor.fetchone()

if not admin_exists:
    cursor.execute('''
    INSERT INTO users (username, password, role)
    VALUES (?, ?, ?)
    ''', ('admin', 'admin123', 'Admin'))

# Check user exists
cursor.execute("SELECT * FROM users WHERE username='user'")
user_exists = cursor.fetchone()

if not user_exists:
    cursor.execute('''
    INSERT INTO users (username, password, role)
    VALUES (?, ?, ?)
    ''', ('user', 'user123', 'User'))

# Save changes
conn.commit()

print("Database and users created successfully ✅")

# Close connection
conn.close()