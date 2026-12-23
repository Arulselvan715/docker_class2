from flask import Flask, request, redirect

app = Flask(__name__)
tasks = []

@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        task = request.form.get("task", "").strip()
        if task:
            tasks.append(task)
        return redirect("/")

    items = "".join(f"<li>{task}</li>" for task in tasks)
    return f"""
    <html><head><title>Student Task Tracker</title></head>
    <body style='font-family:Arial; margin:40px'>
      <h1>Student Task Tracker</h1>
      <form method='post'>
        <input name='task' placeholder='Enter a task' required>
        <button type='submit'>Add Task</button>
      </form>
      <h2>My Tasks</h2><ul>{items}</ul>
    </body></html>
    """

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
