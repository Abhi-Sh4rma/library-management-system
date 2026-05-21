from flask import Flask, render_template, request, redirect, url_for
import sqlite3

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
if __name__ == '__main__':
    app.run(debug=True)