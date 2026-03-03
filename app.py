from flask import Flask, render_template, request, redirect, url_for, Response
import sqlite3
import os
import time
from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# ─── PROMETHEUS METRICS ───────────────────────────────────────────────────────

# Count how many times each page is visited
REQUEST_COUNT = Counter(
    'flask_request_count_total',
    'Total number of HTTP requests',
    ['method', 'endpoint', 'status']
)

# Track how long each request takes
REQUEST_LATENCY = Histogram(
    'flask_request_latency_seconds',
    'Request latency in seconds',
    ['endpoint']
)

# Track total number of tasks in the database
TASK_COUNT = Gauge(
    'task_manager_total_tasks',
    'Total number of tasks in the database'
)

# Count CRUD operations
TASK_OPERATIONS = Counter(
    'task_manager_operations_total',
    'Total CRUD operations performed',
    ['operation']  # add, edit, delete, toggle
)

# ─── HELPER: update task count gauge ─────────────────────────────────────────
def update_task_gauge():
    conn = get_db_connection()
    count = conn.execute('SELECT COUNT(*) FROM tasks').fetchone()[0]
    conn.close()
    TASK_COUNT.set(count)

# ─── MIDDLEWARE: track every request ─────────────────────────────────────────
@app.before_request
def start_timer():
    request._start_time = time.time()

@app.after_request
def track_metrics(response):
    latency = time.time() - request._start_time
    endpoint = request.endpoint or 'unknown'
    REQUEST_COUNT.labels(
        method=request.method,
        endpoint=endpoint,
        status=response.status_code
    ).inc()
    REQUEST_LATENCY.labels(endpoint=endpoint).observe(latency)
    return response

# ─── DATABASE SETUP ───────────────────────────────────────────────────────────
def get_db_connection():
    conn = sqlite3.connect('tasks.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER DEFAULT 0
        )
    ''')
    conn.commit()
    conn.close()

init_db()
update_task_gauge()

# ─── ROUTES ──────────────────────────────────────────────────────────────────

# Prometheus scrape endpoint
@app.route('/metrics')
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)

# Intro page
@app.route('/intro')
def intro():
    return render_template('intro.html')

# Home → intro
@app.route('/')
def home():
    return redirect(url_for('intro'))

# Task list
@app.route('/tasks')
def index():
    conn = get_db_connection()
    tasks = conn.execute('SELECT * FROM tasks').fetchall()
    conn.close()
    update_task_gauge()
    return render_template('index.html', tasks=tasks)

# Add task
@app.route('/add', methods=('GET', 'POST'))
def add():
    if request.method == 'POST':
        title = request.form['title']
        if not title:
            return 'Title is required!', 400
        conn = get_db_connection()
        conn.execute('INSERT INTO tasks (title) VALUES (?)', (title,))
        conn.commit()
        conn.close()
        TASK_OPERATIONS.labels(operation='add').inc()
        update_task_gauge()
        return redirect(url_for('index'))
    return render_template('add.html')

# Edit task
@app.route('/edit/<int:id>', methods=('GET', 'POST'))
def edit(id):
    conn = get_db_connection()
    task = conn.execute('SELECT * FROM tasks WHERE id = ?', (id,)).fetchone()
    if task is None:
        conn.close()
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form['title']
        conn.execute('UPDATE tasks SET title = ? WHERE id = ?', (title, id))
        conn.commit()
        conn.close()
        TASK_OPERATIONS.labels(operation='edit').inc()
        return redirect(url_for('index'))
    conn.close()
    return render_template('edit.html', task=task)

# Delete task
@app.route('/delete/<int:id>')
def delete(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM tasks WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    TASK_OPERATIONS.labels(operation='delete').inc()
    update_task_gauge()
    return redirect(url_for('index'))

# Toggle completion
@app.route('/toggle/<int:id>')
def toggle(id):
    conn = get_db_connection()
    task = conn.execute('SELECT completed FROM tasks WHERE id = ?', (id,)).fetchone()
    if task:
        new_status = 0 if task['completed'] else 1
        conn.execute('UPDATE tasks SET completed = ? WHERE id = ?', (new_status, id))
        conn.commit()
        TASK_OPERATIONS.labels(operation='toggle').inc()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5000)
