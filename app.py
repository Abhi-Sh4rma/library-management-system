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


if __name__ == '__main__':
    app.run(debug=True)