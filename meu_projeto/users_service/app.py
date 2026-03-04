from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('users.db')
    conn.execute('CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, nome TEXT)')
    conn.close()

@app.route('/users', methods=['GET', 'POST'])
def manage_users():
    conn = sqlite3.connect('users.db')
    if request.method == 'POST':
        nome = request.json.get('nome')
        conn.execute('INSERT INTO users (nome) VALUES (?)', (nome,))
        conn.commit()
        conn.close()
        return jsonify({'status': 'created'}), 201
    
    cursor = conn.execute('SELECT * FROM users')
    users = [{'id': row[0], 'nome': row[1]} for row in cursor.fetchall()]
    conn.close()
    return jsonify(users)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5001)