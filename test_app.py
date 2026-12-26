"""Run with python -m unittest -v from the repository root."""
import os
import unittest
from unittest.mock import patch

# The module also creates a WSGI application. Isolate that database on import.
with patch.dict(os.environ, {"TODO_DATABASE_URL": "sqlite:///:memory:"}):
    from app import create_app, db, Todo


class TaskTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:"})
        self.client = self.app.test_client()
        self.assertIn(b"Your first task", self.client.get("/").data)
        with self.client.session_transaction() as session:
            self.token = session["form_token"]

    def submit(self, path="/", title="First", desc="Details"):
        return self.client.post(path, data=dict(form_token=self.token, title=title, desc=desc))

    def test_lifecycle(self):
        self.assertEqual(self.submit(title="  First  ").status_code, 303)
        with self.app.app_context():
            self.assertEqual(db.session.get(Todo, 1).title, "First")
        self.assertIn(b"First", self.client.get("/Update/1").data)
        self.assertEqual(self.submit("/Update/1", "<b>Second</b>").status_code, 303)
        self.assertIn(b"&lt;b&gt;Second&lt;/b&gt;", self.client.get("/").data)
        self.assertEqual(self.client.get("/Delete/1").status_code, 405)
        self.assertEqual(self.client.post("/Delete/1").status_code, 400)
        self.assertEqual(self.submit("/Delete/1").status_code, 303)
        self.assertIn(b"Your first task", self.client.get("/").data)

    def test_invalid_fields(self):
        for title, desc in [(" ", "ok"), ("ok", ""), ("x"*201, "ok"), ("ok", "x"*501)]:
            with self.subTest(lengths=(len(title), len(desc))):
                self.assertEqual(self.submit(title=title, desc=desc).status_code, 400)
        self.assertIn(b"Your first task", self.client.get("/").data)

    def test_missing_task(self):
        self.assertEqual(self.client.get("/Update/99").status_code, 404)
        self.assertEqual(self.submit("/Delete/99").status_code, 404)

    def test_token_is_session_bound(self):
        another = self.app.test_client()
        another.get("/")
        self.assertEqual(another.post("/", data={"form_token": self.token,
                         "title": "A", "desc": "B"}).status_code, 400)
