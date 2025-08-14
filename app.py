from flask import Flask, jsonify
import os
from datetime import datetime
import sqlite3

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'test-secret-key-123')


# Database path
def get_database_path():
    if os.path.exists('/app/data'):
        return '/app/data/test.db'
    return 'test.db'


DATABASE_PATH = get_database_path()


# Database setup
def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute("INSERT OR IGNORE INTO messages (id, content) VALUES (1, 'Railway test mesajı!')")
    conn.commit()
    conn.close()


@app.route('/')
def home():
    return '''
    <h1>🚂 Railway Flask Test</h1>
    <p>Merhaba! Bu basit Flask uygulaması Railway'de çalışıyor.</p>
    <ul>
        <li><a href="/api/info">Sistem Bilgisi</a></li>
        <li><a href="/api/database">Database Test</a></li>
    </ul>
    <p>Zaman: ''' + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + '''</p>
    '''


@app.route('/api/info')
def system_info():
    return jsonify({
        'platform': 'Railway' if os.environ.get('RAILWAY_ENVIRONMENT') else 'Local',
        'database_path': DATABASE_PATH,
        'database_exists': os.path.exists(DATABASE_PATH),
        'volume_mounted': os.path.exists('/app/data'),
        'current_time': datetime.now().isoformat()
    })


@app.route('/api/database')
def database_test():
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        cursor = conn.execute('SELECT COUNT(*) as count FROM messages')
        count = cursor.fetchone()[0]
        conn.close()

        return jsonify({
            'success': True,
            'message_count': count,
            'database_path': DATABASE_PATH
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })


if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)