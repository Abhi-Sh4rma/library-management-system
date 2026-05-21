from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime, timedelta
app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def login():

    error = None

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        # Connect database
        conn = sqlite3.connect('database/library.db')
        cursor = conn.cursor()

        # Check user
        cursor.execute('''
        SELECT * FROM users
        WHERE username=? AND password=? AND role=?
        ''', (username, password, role))

        user = cursor.fetchone()

        conn.close()

        if user:
            return redirect(url_for('dashboard', role=role))
        else:
            error = "Invalid Credentials"

    return render_template('login.html', error=error)


@app.route('/dashboard/<role>')
def dashboard(role):
    return render_template('dashboard.html', role=role)
@app.route('/add_book', methods=['GET', 'POST'])
def add_book():

    success = None
    error = None

    if request.method == 'POST':

        book_type = request.form['type']
        title = request.form['title']
        author = request.form['author']
        serial_no = request.form['serial_no']

        # Validation
        if not title or not author or not serial_no:
            error = "All fields are mandatory!"

        else:

            conn = sqlite3.connect('database/library.db')
            cursor = conn.cursor()

            cursor.execute('''
            INSERT INTO books (title, author, serial_no, type)
            VALUES (?, ?, ?, ?)
            ''', (title, author, serial_no, book_type))

            conn.commit()
            conn.close()

            success = "Book added successfully ✅"

    return render_template(
        'add_book.html',
        success=success,
        error=error
    )
@app.route('/view_books')
def view_books():

    conn = sqlite3.connect('database/library.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books")

    books = cursor.fetchall()

    conn.close()

    return render_template(
        'view_books.html',
        books=books
    )
@app.route('/update_book', methods=['GET', 'POST'])
def update_book():

    success = None
    error = None

    conn = sqlite3.connect('database/library.db')
    cursor = conn.cursor()

    # Fetch books
    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    if request.method == 'POST':

        book_id = request.form['book_id']
        book_type = request.form['type']
        title = request.form['title']
        author = request.form['author']
        serial_no = request.form['serial_no']

        # Validation
        if not title or not author or not serial_no:
            error = "All fields are mandatory!"

        else:

            cursor.execute('''
            UPDATE books
            SET title=?, author=?, serial_no=?, type=?
            WHERE id=?
            ''', (title, author, serial_no, book_type, book_id))

            conn.commit()

            success = "Book updated successfully ✅"

    conn.close()

    return render_template(
        'update_book.html',
        books=books,
        success=success,
        error=error
    )

@app.route('/issue_book', methods=['GET', 'POST'])
def issue_book():

    success = None
    error = None

    conn = sqlite3.connect('database/library.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM books")
    books = cursor.fetchall()

    today = datetime.today().strftime('%Y-%m-%d')

    max_return = datetime.today() + timedelta(days=15)

    max_return_date = max_return.strftime('%Y-%m-%d')

    if request.method == 'POST':

        book_id = request.form['book_id']

        selected_book = None

        for book in books:
            if str(book[0]) == str(book_id):
                selected_book = book

        author = selected_book[2]

        issue_date = request.form['issue_date']
        return_date = request.form['return_date']
        remarks = request.form['remarks']

        if not issue_date or not return_date:
            error = "Please fill required fields!"

        else:

            cursor.execute('''
            INSERT INTO transactions
            (
                book_id,
                title,
                author,
                issue_date,
                return_date,
                remarks
            )

            VALUES (?, ?, ?, ?, ?, ?)
            ''',

            (
                selected_book[0],
                selected_book[1],
                author,
                issue_date,
                return_date,
                remarks
            ))

            conn.commit()

            success = "Book issued successfully ✅"

    conn.close()

    return render_template(
        'issue_book.html',
        books=books,
        success=success,
        error=error,
        today=today,
        max_return_date=max_return_date
    )

@app.route('/return_book', methods=['GET', 'POST'])
def return_book():

    success = None

    conn = sqlite3.connect('database/library.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM transactions")

    transactions = cursor.fetchall()

    if request.method == 'POST':

        transaction_id = request.form['transaction_id']
        serial_no = request.form['serial_no']
        success = "Book return initiated successfully ✅"

    conn.close()

    return render_template(
        'return_book.html',
        transactions=transactions,
        success=success
    )
if __name__ == '__main__':
    app.run(debug=True)