from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session
)
import sqlite3
from datetime import datetime, timedelta
app = Flask(__name__)
app.secret_key = 'library_secret_key'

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

            session['username'] = username
            session['role'] = role

            return redirect(url_for('dashboard', role=role))
        else:
            error = "Invalid Credentials"

    return render_template('login.html', error=error)

@app.route('/signup', methods=['GET', 'POST'])
def signup():

    success = None
    error = None

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        conn = sqlite3.connect('database/library.db')
        cursor = conn.cursor()

        # Check existing user
        cursor.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            error = "Username already exists!"

        else:

            cursor.execute('''
            INSERT INTO users
            (username, password, role)

            VALUES (?, ?, ?)
            ''',

            (
                username,
                password,
                role
            ))

            conn.commit()

            success = "Account created successfully ✅"

        conn.close()

    return render_template(
        'signup.html',
        success=success,
        error=error
    )
@app.route('/dashboard/<role>')
def dashboard(role):

    if 'username' not in session:
        return redirect(url_for('login'))

    return render_template(
        'dashboard.html',
        role=role
    )
@app.route('/logout')
def logout():

    session.clear()

    return redirect(url_for('login'))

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
            INSERT INTO books
            (
                title,
                author,
                serial_no,
                type
            )

            VALUES (?, ?, ?, ?)
            ''',

            (
                title,
                author,
                serial_no,
                book_type
            ))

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
        return redirect(
        url_for(
            'pay_fine',
            transaction_id=transaction_id
        )
    )

    conn.close()

    return render_template(
        'return_book.html',
        transactions=transactions,
        success=success
    )
@app.route('/pay_fine/<int:transaction_id>', methods=['GET', 'POST'])
def pay_fine(transaction_id):

    success = None
    error = None

    conn = sqlite3.connect('database/library.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM transactions WHERE id=?",
        (transaction_id,)
    )

    transaction = cursor.fetchone()

    title = transaction[2]
    author = transaction[3]

    return_date = datetime.strptime(
        transaction[5],
        '%Y-%m-%d'
    )

    today = datetime.today()

    late_days = (today - return_date).days

    fine = 0

    if late_days > 0:
        fine = late_days * 10

    if request.method == 'POST':

        fine_paid =request.form.get('fine_paid')

        if fine > 0 and not fine_paid:

            error ="Please pay fine before confirming!"

        else:

            success ="Book returned successfully ✅"

    conn.close()

    return render_template(
        'pay_fine.html',
        title=title,
        author=author,
        fine=fine,
        success=success,
        error=error
    )

@app.route('/add_membership', methods=['GET', 'POST'])
def add_membership():

    success = None
    error = None

    if request.method == 'POST':

        member_name = request.form['member_name']
        email = request.form['email']
        phone = request.form['phone']
        membership_type = request.form['membership_type']

        # Validation
        if not member_name or not email or not phone:

            error = "All fields are mandatory!"

        else:

            conn = sqlite3.connect('database/library.db')
            cursor = conn.cursor()

            cursor.execute('''
            INSERT INTO memberships
            (
                member_name,
                email,
                phone,
                membership_type
            )

            VALUES (?, ?, ?, ?)
            ''',

            (
                member_name,
                email,
                phone,
                membership_type
            ))

            conn.commit()
            conn.close()

            success = "Membership added successfully ✅"

    return render_template(
        'add_membership.html',
        success=success,
        error=error
    )
@app.route('/reports')
def reports():

    conn = sqlite3.connect('database/library.db')
    cursor = conn.cursor()

    # Total books
    cursor.execute("SELECT COUNT(*) FROM books")
    total_books = cursor.fetchone()[0]

    # Total memberships
    cursor.execute("SELECT COUNT(*) FROM memberships")
    total_memberships = cursor.fetchone()[0]

    # Total transactions
    cursor.execute("SELECT COUNT(*) FROM transactions")
    total_transactions = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'reports.html',
        total_books=total_books,
        total_memberships=total_memberships,
        total_transactions=total_transactions
    )
if __name__ == '__main__':
    app.run()