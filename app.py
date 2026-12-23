
import os
import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

DB_PATH = os.environ.get("DB_PATH", "data/tasks.db")
os.makedirs(os.path.dirname(DB_PATH) or ".", exist_ok=True)


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'Medium',
                due_date TEXT,
                completed INTEGER DEFAULT 0
            )
        """)


initialize_database()


@app.route("/")
def home():
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "all")
    priority = request.args.get("priority", "all")

    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    if search:
        query += " AND title LIKE ?"
        params.append(f"%{search}%")

    if status == "pending":
        query += " AND completed = 0"
    elif status == "completed":
        query += " AND completed = 1"

    if priority in ["High", "Medium", "Low"]:
        query += " AND priority = ?"
        params.append(priority)

    query += " ORDER BY completed ASC, id DESC"

    with get_db() as conn:
        tasks = conn.execute(query, params).fetchall()

        total = conn.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]

        completed = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 1"
        ).fetchone()[0]

        pending = total - completed

    return render_template_string(PAGE,
        tasks=tasks,
        total=total,
        completed=completed,
        pending=pending,
        search=search,
        status=status,
        priority=priority
    )


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form.get("title", "").strip()
    priority = request.form.get("priority", "Medium")
    due_date = request.form.get("due_date", "").strip()

    if title and len(title) <= 200:
        if priority not in ["High", "Medium", "Low"]:
            priority = "Medium"

        with get_db() as conn:
            conn.execute("""
                INSERT INTO tasks (title, priority, due_date)
                VALUES (?, ?, ?)
            """, (title, priority, due_date or None))

    return redirect("/")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    with get_db() as conn:
        conn.execute("""
            UPDATE tasks
            SET completed = CASE WHEN completed = 0 THEN 1 ELSE 0 END
            WHERE id = ?
        """, (task_id,))

    return redirect(request.referrer or "/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?", (task_id,)
        )

    return redirect(request.referrer or "/")


PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>StudentFlow | Task Management</title>

<style>
* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: Inter, Arial, sans-serif;
    background: #f5f7fb;
    color: #182230;
}

.layout {
    display: flex;
    min-height: 100vh;
}

/* Sidebar */

.sidebar {
    width: 245px;
    background: #17243b;
    color: white;
    padding: 30px 20px;
    flex-shrink: 0;
}

.brand {
    font-size: 23px;
    font-weight: 800;
    margin-bottom: 45px;
}

.brand span {
    color: #6c9cff;
}

.nav-title {
    color: #8d9bb2;
    font-size: 11px;
    font-weight: bold;
    letter-spacing: 1.5px;
    margin: 25px 10px 12px;
}

.nav-item {
    display: block;
    padding: 13px 15px;
    color: #c6d0df;
    text-decoration: none;
    border-radius: 9px;
    margin-bottom: 7px;
    font-size: 14px;
}

.nav-item.active,
.nav-item:hover {
    background: #293b5b;
    color: white;
}

/* Main content */

.main {
    flex: 1;
    min-width: 0;
    padding: 35px 45px;
}

.topbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 35px;
    gap: 15px;
}

.topbar h1 {
    font-size: 27px;
    font-weight: 750;
}

.subtitle {
    color: #8791a2;
    font-size: 14px;
    margin-top: 7px;
}

.profile {
    background: white;
    padding: 11px 16px;
    border-radius: 10px;
    border: 1px solid #e9edf3;
    font-size: 13px;
    font-weight: 600;
}

/* Statistics */

.stats {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 20px;
    margin-bottom: 30px;
}

.stat-card {
    background: white;
    padding: 23px;
    border-radius: 13px;
    border: 1px solid #e9edf3;
}

.stat-label {
    color: #8791a2;
    font-size: 13px;
    font-weight: 600;
}

.stat-number {
    font-size: 32px;
    font-weight: 750;
    margin-top: 12px;
}

.stat-note {
    font-size: 12px;
    color: #8791a2;
    margin-top: 5px;
}

/* Content cards */

.card {
    background: white;
    border: 1px solid #e9edf3;
    border-radius: 13px;
    padding: 25px;
    margin-bottom: 25px;
}

.card-heading {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    gap: 10px;
}

.card-heading h2 {
    font-size: 17px;
}

/* Form */

.add-form {
    display: grid;
    grid-template-columns: 2fr 1fr 1fr auto;
    gap: 12px;
}

input, select {
    width: 100%;
    padding: 12px 13px;
    border: 1px solid #dfe5ee;
    border-radius: 8px;
    outline: none;
    font-size: 13px;
    background: white;
    color: #263247;
}

input:focus, select:focus {
    border-color: #5287ee;
    box-shadow: 0 0 0 3px #5287ee18;
}

button {
    cursor: pointer;
    border: none;
    border-radius: 8px;
    padding: 12px 17px;
    font-weight: 600;
    font-size: 13px;
}

.primary-btn {
    background: #386fe5;
    color: white;
}

.primary-btn:hover {
    background: #285bc8;
}

/* Search and filters */

.filters {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
}

.search-box {
    flex: 1;
    min-width: 180px;
}

/* Task rows */

.task-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
}

.task-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 15px;
    padding: 17px;
    border: 1px solid #edf0f5;
    border-radius: 10px;
    transition: background .2s;
}

.task-row:hover {
    background: #fafbfe;
}

.task-info {
    min-width: 0;
}

.task-title {
    font-size: 14px;
    font-weight: 650;
    overflow-wrap: anywhere;
}

.task-title.done {
    text-decoration: line-through;
    color: #9aa3b2;
}

.task-meta {
    display: flex;
    gap: 13px;
    flex-wrap: wrap;
    margin-top: 9px;
    color: #8791a2;
    font-size: 12px;
}

.priority {
    font-weight: 700;
}

.high { color: #e05252; }
.medium { color: #d28a26; }
.low { color: #21966c; }

.status {
    display: inline-block;
    padding: 5px 9px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
}

.pending {
    background: #fff4df;
    color: #b7791f;
}

.finished {
    background: #e7f8ef;
    color: #168455;
}

.actions {
    display: flex;
    gap: 7px;
    flex-shrink: 0;
}

.complete-btn {
    background: #e9f6ef;
    color: #168455;
}

.undo-btn {
    background: #eef2ff;
    color: #4266c5;
}

.delete-btn {
    background: #fff0f0;
    color: #d44848;
}

.empty {
    text-align: center;
    padding: 45px 15px;
    color: #8791a2;
}

.empty strong {
    display: block;
    color: #334155;
    font-size: 16px;
    margin-bottom: 8px;
}

/* Responsive */

@media(max-width: 1000px) {
    .main { padding: 25px; }
    .add-form { grid-template-columns: 1fr 1fr; }
}

@media(max-width: 700px) {
    .layout { display: block; }
    .sidebar {
        width: 100%;
        padding: 18px;
    }
    .brand { margin-bottom: 15px; }
    .nav-title { display: none; }
    .sidebar nav { display: flex; gap: 5px; flex-wrap: wrap; }
    .nav-item { padding: 10px; margin: 0; }
    .main { padding: 20px 15px; }
    .stats { gap: 9px; }
    .stat-card { padding: 14px; }
    .stat-number { font-size: 24px; }
    .stat-label { font-size: 11px; }
    .add-form { grid-template-columns: 1fr; }
    .topbar { align-items: flex-start; }
    .profile { display: none; }
    .task-row { align-items: flex-start; flex-direction: column; }
    .actions { width: 100%; }
}
</style>
</head>

<body>
<div class="layout">

    <aside class="sidebar">
        <div class="brand">Student<span>Flow.</span></div>

        <div class="nav-title">WORKSPACE</div>

        <nav>
            <a href="/" class="nav-item active">▦ Dashboard</a>
            <a href="/?status=pending" class="nav-item">◷ Pending Tasks</a>
            <a href="/?status=completed" class="nav-item">✓ Completed Tasks</a>
        </nav>

        <div class="nav-title">MANAGEMENT</div>

        <nav>
            <a href="/" class="nav-item">☷ All Tasks</a>
        </nav>
    </aside>

    <main class="main">

        <header class="topbar">
            <div>
                <h1>Dashboard</h1>
                <p class="subtitle">
                    Manage your assignments and stay productive.
                </p>
            </div>
            <div class="profile">Student Workspace</div>
        </header>

        <section class="stats">

            <div class="stat-card">
                <div class="stat-label">TOTAL TASKS</div>
                <div class="stat-number">{{ total }}</div>
                <div class="stat-note">All your tasks</div>
            </div>

            <div class="stat-card">
                <div class="stat-label">PENDING TASKS</div>
                <div class="stat-number">{{ pending }}</div>
                <div class="stat-note">Waiting to be completed</div>
            </div>

            <div class="stat-card">
                <div class="stat-label">COMPLETED TASKS</div>
                <div class="stat-number">{{ completed }}</div>
                <div class="stat-note">Successfully finished</div>
            </div>

        </section>

        <section class="card">
            <div class="card-heading">
                <h2>＋ Create a New Task</h2>
            </div>

            <form action="/add" method="POST" class="add-form">
                <input
                    type="text"
                    name="title"
                    placeholder="What do you need to do?"
                    maxlength="200"
                    required
                >

                <select name="priority">
                    <option value="High">High Priority</option>
                    <option value="Medium" selected>Medium Priority</option>
                    <option value="Low">Low Priority</option>
                </select>

                <input type="date" name="due_date">

                <button class="primary-btn" type="submit">
                    + Add Task
                </button>
            </form>
        </section>

        <section class="card">

            <div class="card-heading">
                <h2>Your Tasks</h2>
                <span class="stat-label">{{ tasks|length }} displayed</span>
            </div>

            <form action="/" method="GET" class="filters">

                <input
                    class="search-box"
                    type="search"
                    name="search"
                    placeholder="Search your tasks..."
                    value="{{ search }}"
                >

                <select name="status">
                    <option value="all" {% if status == 'all' %}selected{% endif %}>All Status</option>
                    <option value="pending" {% if status == 'pending' %}selected{% endif %}>Pending</option>
                    <option value="completed" {% if status == 'completed' %}selected{% endif %}>Completed</option>
                </select>

                <select name="priority">
                    <option value="all">All Priorities</option>
                    <option value="High" {% if priority == 'High' %}selected{% endif %}>High</option>
                    <option value="Medium" {% if priority == 'Medium' %}selected{% endif %}>Medium</option>
                    <option value="Low" {% if priority == 'Low' %}selected{% endif %}>Low</option>
                </select>

                <button class="primary-btn" type="submit">Filter</button>
                <a href="/" style="align-self:center;color:#64748b;font-size:13px;text-decoration:none;">Reset</a>

            </form>

            <div style="height:20px"></div>

            <div class="task-list">

                {% for task in tasks %}

                <div class="task-row">

                    <div class="task-info">

                        <div class="task-title {{ 'done' if task.completed else '' }}">
                            {{ task.title }}
                        </div>

                        <div class="task-meta">

                            <span class="priority {{ task.priority.lower() }}">
                                ● {{ task.priority }} Priority
                            </span>

                            <span>
                                Due: {{ task.due_date or 'No deadline' }}
                            </span>

                            <span class="status {{ 'finished' if task.completed else 'pending' }}">
                                {{ 'Completed' if task.completed else 'Pending' }}
                            </span>

                        </div>

                    </div>

                    <div class="actions">

                        <form action="/complete/{{ task.id }}" method="POST">
                            <button
                                class="{{ 'undo-btn' if task.completed else 'complete-btn' }}"
                                type="submit">
                                {{ 'Undo' if task.completed else '✓ Complete' }}
                            </button>
                        </form>

                        <form
                            action="/delete/{{ task.id }}"
                            method="POST"
                            onsubmit="return confirm('Are you sure you want to delete this task?');"
                        >
                            <button class="delete-btn" type="submit">
                                Delete
                            </button>
                        </form>

                    </div>

                </div>

                {% else %}

                <div class="empty">
                    <strong>No tasks found</strong>
                    Add a task or change your filters to get started.
                </div>

                {% endfor %}

            </div>

        </section>

    </main>
</div>
</body>
</html>
"""


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
