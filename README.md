# MyTodo · A shared task list in Flask

Create a task, edit its details and remove it when the work is done. The app renders HTML on the server and stores tasks in SQLite. It runs locally without a JavaScript build or external UI services.

[Request handlers](app.py) · [Task list](templates/index.html) · [Integration tests](test_app.py)

## Run locally

```bash
python -m venv .venv
# macOS or Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest -v
python -m flask --app app run
```

Open [localhost:5000](http://127.0.0.1:5000/). For a fresh database, set `TODO_DATABASE_URL=sqlite:///tasks.db` before launching. The default keeps compatibility with the original todo.db. Use a stable, private `SECRET_KEY` across workers and restarts to keep signed form sessions valid.

## What the tests exercise

| Case | Expected behavior |
|---|---|
| Create and refresh | A 303 redirect opens the list without repeating the write |
| Edit a title containing HTML | The browser displays the characters as text |
| Follow a deletion URL with GET | The server returns 405 and keeps the task |
| Submit a token from another session | The server rejects the request with 400 |
| Request a missing record | Both edit and delete return 404 |

The tests use in-memory databases. The app has one shared list and no account-level isolation. Anyone who can reach the list can edit it. Use a local environment for the demo.
