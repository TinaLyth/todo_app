from flask import Flask, render_template, request, jsonify
import sqlite3
import os

# 初始化Flask
app = Flask(__name__)

# ========== 关键：硬编码你的数据库绝对路径（必须改！） ==========
# 把下面的路径改成你实际的todo_app文件夹路径！
# 示例：如果app.py在 D:\Desktop\todo_app ，就写这个路径
DB_PATH = r"D:\Desktop\todo_app\todo.db"

# ---------------------- 核心：查询前强制建表 ----------------------
def ensure_table_exists():
    """每次操作前检查，不存在则创建todos表（暴力解决）"""
    # 1. 确保数据库文件存在（不存在则创建空文件）
    if not os.path.exists(DB_PATH):
        open(DB_PATH, 'w').close()
        print(f"创建空数据库文件：{DB_PATH}")
    
    # 2. 连接并强制建表
    conn = sqlite3.connect(DB_PATH)
    conn.execute('''
    CREATE TABLE IF NOT EXISTS todos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        is_completed INTEGER DEFAULT 0,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    ''')
    conn.commit()
    conn.close()

# ---------------------- 所有路由都先执行建表检查 ----------------------
@app.route('/')
def index():
    # 第一步：强制确保表存在
    ensure_table_exists()
    # 第二步：查询数据
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # 行转字典
    cursor = conn.execute('SELECT id, content, is_completed, create_time FROM todos ORDER BY create_time DESC')
    todos = [dict(t) for t in cursor.fetchall()]
    conn.close()
    return render_template('index.html', todos=todos)

@app.route('/add', methods=['POST'])
def add_todo():
    ensure_table_exists()  # 先确保表存在
    content = request.json.get('content', '').strip()
    if not content:
        return jsonify({'code':1, 'msg':'请输入待办内容'})
    
    conn = sqlite3.connect(DB_PATH)
    conn.execute('INSERT INTO todos (content) VALUES (?)', (content,))
    conn.commit()
    conn.close()
    return jsonify({'code':0, 'msg':'添加成功'})

@app.route('/delete/<int:todo_id>', methods=['POST'])
def delete_todo(todo_id):
    ensure_table_exists()  # 先确保表存在
    conn = sqlite3.connect(DB_PATH)
    conn.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
    conn.commit()
    conn.close()
    return jsonify({'code':0, 'msg':'删除成功'})

@app.route('/toggle/<int:todo_id>', methods=['POST'])
def toggle_todo(todo_id):
    ensure_table_exists()  # 先确保表存在
    conn = sqlite3.connect(DB_PATH)
    # 获取当前状态并反转
    cursor = conn.execute('SELECT is_completed FROM todos WHERE id = ?', (todo_id,))
    res = cursor.fetchone()
    if not res:
        conn.close()
        return jsonify({'code':1, 'msg':'待办不存在'})
    new_status = 1 - res[0]
    conn.execute('UPDATE todos SET is_completed = ? WHERE id = ?', (new_status, todo_id))
    conn.commit()
    conn.close()
    return jsonify({'code':0, 'msg':'状态更新成功'})

# ---------------------- 启动应用 ----------------------
if __name__ == '__main__':
    # 启动前先建表
    ensure_table_exists()
    print(f"数据库路径：{DB_PATH}")
    print(f"数据库文件是否存在：{os.path.exists(DB_PATH)}")
    app.run(debug=True, host='127.0.0.1', port=5000)