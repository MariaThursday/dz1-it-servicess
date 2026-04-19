# простой сайт с бд (sqlite)
from flask import Flask, render_template, request, jsonify
import sqlite3

app = Flask(__name__)

# создаём бд и таблицу при запуске
def init_db():
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER
        )
    ''')
    conn.commit()
    conn.close()

# добавить пользователя
def add_user(name, age):
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", (name, age))
    conn.commit()
    conn.close()

# получить всех пользователей
def get_users():
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    return users

# главная страница
@app.route('/')
def index():
    users = get_users()
    return render_template('index.html', users=users)

# api для добавления пользователя (ajax)
@app.route('/add_user', methods=['POST'])
def add_user_route():
    data = request.get_json()
    name = data.get('name')
    age = data.get('age')
    if name and age:
        add_user(name, age)
        return jsonify({'success': True, 'users': get_users()})
    return jsonify({'success': False, 'error': 'не все поля заполнены'})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)