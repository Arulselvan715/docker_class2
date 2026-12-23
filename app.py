
import os
import sqlite3
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

DB_PATH = os.environ.get("DB_PATH", "/data/tasks.db")

# Create database directory
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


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

    with get_db() as conn:
        if search:
            tasks = conn.execute(
                "SELECT * FROM tasks WHERE title LIKE ? ORDER BY id DESC",
                (f"%{search}%",)
            ).fetchall()
        else:
            tasks = conn.execute(
                "SELECT * FROM tasks ORDER BY id DESC"
            ).fetchall()

        total = conn.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]

        completed = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE completed = 1"
        ).fetchone()[0]

    pending = total - completed

    return render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Student Task Tracker</title>
        <meta name="viewport" content="width=device-width, initial-scale=1">

        <style>
            body {
                font-family: Arial, sans-serif;
                background: #f3f4f6;
                margin: 0;
                padding: 30px;
            }

            .container {
                max-width: 850px;
                margin: auto;
                background: white;
                padding: 30px;
                border-radius: 12px;
            }

            h1 {
                color: #2563eb;
                text-align: center;
            }

            .stats {
                display: flex;
                justify-content: space-around;
                gap: 10px;
                margin: 25px 0;
            }

            .stat {
                background: #eff6ff;
                padding: 15px;
                border-radius: 8px;
                text-align: center;
                flex: 1;
            }

            input, select, button {
                padding: 11px;
                margin: 5px 0;
                border: 1px solid #ddd;
                border-radius: 6px;
            }

            input[name="title"] {
                width: 95%;
            }

            button {
                background: #2563eb;
                color: white;
                border: none;
                cursor: pointer;
            }

            .task {
                background: #f9fafb;
                padding: 15px;
                margin-top: 12px;
                border-radius: 8px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 10px;
            }

            .completed {
                text-decoration: line-through;
                color: gray;
            }

            .high { color: #dc2626; }
            .medium { color: #d97706; }
            .low { color: #16a34a; }

            .delete {
                background: #dc2626;
            }

            .complete {
                background: #16a34a;
            }

            .actions {
                display: flex;
                gap: 5px;
            }

            @media(max-width: 600px) {
                body { padding: 10px; }
                .container { padding: 15px; }
                .task { flex-direction: column; align-items: flex-start; }
                .stats { flex-wrap: wrap; }
            }
        </style>
    </head>

    <body>
        <div class="container">

            <h1>Student Task Tracker</h1>
            <p style="text-align:center;color:gray">
                Organize your studies and manage your daily tasks.
            </p>

            <div class="stats">
                <div class="stat">
                    <h2>{{ total }}</h2>
                    Total Tasks
                </div>

                <div class="stat">
                    <h2>{{ pending }}</h2>
                    Pending
                </div>

                <div class="stat">
                    <h2>{{ completed }}</h2>
                    Completed
                </div>
            </div>

            <h2>Add New Task</h2>

            <form action="/add" method="POST">
                <input
                    type="text"
                    name="title"
                    placeholder="Enter your task"
                    maxlength="200"
                    required
                >

                <br>

                <label>Priority:</label>
                <select name="priority">
                    <option>High</option>
                    <option selected>Medium</option>
                    <option>Low</option>
                </select>

                <label>Due Date:</label>
                <input type="date" name="due_date">

                <button type="submit">Add Task</button>
            </form>

            <hr>

            <h2>My Tasks</h2>

            <form method="GET" action="/">
                <input
                    type="text"
                    name="search"
                    placeholder="Search tasks..."
                    value="{{ search }}"
                >
                <button type="submit">Search</button>
                <a href="/">Clear</a>
            </form>

            {% for task in tasks %}
            <div class="task">

                <div>
                    <h3 class="{{ 'completed' if task.completed else '' }}">
                        {{ task.title }}
                    </h3>

                    <p>
                        Priority:
                        <strong class="{{ task.priority.lower() }}">
                            {{ task.priority }}
                        </strong>
                    </p>

                    <p>Due Date: {{ task.due_date or 'Not set' }}</p>

                    <p>
                        Status:
                        {{ 'Completed' if task.completed else 'Pending' }}
                    </p>
                </div>

                <div class="actions">
                    {% if not task.completed %}
                    <form action="/complete/{{ task.id }}" method="POST">
                        <button class="complete">Complete</button>
                    </form>
                    {% endif %}

                    <form action="/delete/{{ task.id }}" method="POST">
                        <button class="delete">Delete</button>
                    </form>
                </div>

            </div>
            {% else %}
                <p>No tasks found. Add your first task!</p>
            {% endfor %}

        </div>
    </body>
    </html>
    """,
    tasks=tasks,
    total=total,
    pending=pending,
    completed=completed,
    search=search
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
            conn.execute(
                "INSERT INTO tasks (title, priority, due_date) VALUES (?, ?, ?)",
                (title, priority, due_date or None)
            )

    return redirect("/")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    with get_db() as conn:
        conn.execute(
            "UPDATE tasks SET completed = 1 WHERE id = ?",
            (task_id,)
        )

    return redirect("/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    with get_db() as conn:
        conn.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,)
        )

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
