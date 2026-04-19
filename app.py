# генератор pdf с таблицей пользователей
from flask import Flask, render_template, request, jsonify, make_response
import sqlite3
import pdfkit

app = Flask(__name__)

# путь к wkhtmltopdf (укажи свой после установки)
# для windows обычно:
config = pdfkit.configuration(wkhtmltopdf=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe')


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


def add_user(name, age):
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, age) VALUES (?, ?)", (name, age))
    conn.commit()
    conn.close()


def get_users():
    conn = sqlite3.connect('my_database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    conn.close()
    return users


@app.route('/')
def index():
    users = get_users()
    return render_template('index.html', users=users)


@app.route('/add_user', methods=['POST'])
def add_user_route():
    data = request.get_json()
    name = data.get('name')
    age = data.get('age')
    if name and age:
        add_user(name, age)
        return jsonify({'success': True, 'users': get_users()})
    return jsonify({'success': False, 'error': 'не все поля заполнены'})


@app.route('/generate_pdf')
def generate_pdf():
    """генерирует pdf с таблицей всех пользователей"""
    users = get_users()

    # формируем html для pdf
    html_for_pdf = f'''
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>отчёт по пользователям</title>
        <style>
            body {{
                font-family: 'DejaVu Sans', 'Segoe UI', Arial, sans-serif;
                margin: 40px;
                color: #2c3e50;
                background: white;
            }}
            h1 {{
                color: #2c3e50;
                border-bottom: 2px solid #3498db;
                padding-bottom: 10px;
            }}
            h2 {{
                color: #34495e;
                margin-top: 30px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 20px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            }}
            th {{
                background: #3498db;
                color: white;
                padding: 12px;
                text-align: left;
                font-weight: 600;
            }}
            td {{
                padding: 10px 12px;
                border-bottom: 1px solid #ecf0f1;
            }}
            tr:hover {{
                background: #f8f9fa;
            }}
            .footer {{
                margin-top: 40px;
                font-size: 12px;
                color: #7f8c8d;
                text-align: center;
                border-top: 1px solid #ecf0f1;
                padding-top: 20px;
            }}
            .badge {{
                background: #ecf0f1;
                padding: 4px 8px;
                border-radius: 4px;
                font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <h1>📄 отчёт по пользователям</h1>
        <p><span class="badge">дата генерации: {__import__('datetime').datetime.now().strftime('%d.%m.%Y %H:%M:%S')}</span></p>

        <h2>👥 список пользователей</h2>
        <table>
            <thead>
                <tr><th>id</th><th>имя</th><th>возраст</th></tr>
            </thead>
            <tbody>
                {''.join([f'<tr><td>{u[0]}</td><td>{u[1]}</td><td>{u[2]} лет</td></tr>' for u in users]) if users else '<tr><td colspan="3">нет пользователей</td></tr>'}
            </tbody>
        </table>

        <div class="footer">
            сгенерировано сервисом генерации отчётов<br>
            дисциплина: управление ит-сервисами и контентом
        </div>
    </body>
    </html>
    '''

    # генерируем pdf
    try:
        pdf = pdfkit.from_string(html_for_pdf, False, configuration=config)
        response = make_response(pdf)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = 'inline; filename=report_users.pdf'
        return response
    except Exception as e:
        return f'ошибка генерации pdf: {e}', 500


if __name__ == '__main__':
    init_db()
    app.run(debug=True)