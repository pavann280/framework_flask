"""A single shared task list with a database that can be isolated in tests."""
import os
import secrets
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, abort, redirect, render_template, request, session, url_for
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Todo(db.Model):
    sno = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    desc = db.Column(db.String(500), nullable=False)
    date_created = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None)
    )


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=os.getenv("TODO_DATABASE_URL")
        or f"sqlite:///{Path(__file__).with_name('todo.db').resolve().as_posix()}",
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_SAMESITE="Lax",
    )
    app.config.update(config or {})
    db.init_app(app)
    with app.app_context():
        db.create_all()

    @app.before_request
    def protect_forms():
        if request.method == "POST":
            expected = session.get("form_token")
            received = request.form.get("form_token", "")
            if not expected or not secrets.compare_digest(expected.encode(), received.encode()):
                abort(400, "Refresh the task list and try again.")
        elif request.endpoint in ("index", "update") and "form_token" not in session:
            session["form_token"] = secrets.token_hex(24)

    def save(todo):
        title = request.form.get("title", "").strip()
        description = request.form.get("desc", "").strip()
        if not 1 <= len(title) <= 200 or not 1 <= len(description) <= 500:
            abort(400, "Enter a title of 1–200 characters and a description of 1–500.")
        todo.title, todo.desc = title, description
        db.session.add(todo)
        db.session.commit()
        return redirect(url_for("index"), code=303)

    @app.route("/", methods=["GET", "POST"])
    def index():
        if request.method == "POST":
            return save(Todo())
        tasks = db.session.scalars(db.select(Todo).order_by(Todo.sno.desc())).all()
        return render_template("index.html", tasks=tasks)

    @app.post("/Delete/<int:sno>")
    def delete(sno):
        db.session.delete(db.get_or_404(Todo, sno))
        db.session.commit()
        return redirect(url_for("index"), code=303)

    @app.route("/Update/<int:sno>", methods=["GET", "POST"])
    def update(sno):
        todo = db.get_or_404(Todo, sno)
        if request.method == "POST":
            return save(todo)
        return render_template("update.html", todo=todo)

    @app.get("/product")
    def product():
        return "<p>this is a products page!</p>"

    return app


app = create_app()

if __name__ == "__main__":
    app.run()
