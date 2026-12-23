"""Run with: python -m unittest -v"""
import tempfile
import unittest
from pathlib import Path

import app as todo


class TodoTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(todo.app.config.__setitem__, "DB", todo.app.config["DB"])
        todo.app.config["DB"] = Path(folder.name) / "test.db"
        todo.init_db()
        self.client = todo.app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as session:
            self.token = session["csrf"]

    def post(self, url, **data):
        return self.client.post(url, data={"csrf": self.token, **data},
                                follow_redirects=True)

    def rows(self):
        return todo.query("SELECT title, done, due FROM tasks ORDER BY id")

    def test_add_edit_toggle_delete(self):
        self.post("/add", title="Milk", due="2030-01-02")
        self.assertEqual(self.rows(), [("Milk", 0, "2030-01-02")])
        self.assertIn(b"Save changes", self.client.get("/?edit=1").data)
        self.post("/edit/1", title="Oat milk")
        self.post("/toggle/1")
        self.assertEqual(self.rows(), [("Oat milk", 1, "")])
        self.post("/delete/1")
        self.assertEqual(self.rows(), [])

    def test_blank_title_and_bad_date(self):
        self.post("/add", title="   ")
        self.post("/add", title="Call", due="soon")
        self.assertEqual(self.rows(), [("Call", 0, "")])

    def test_filters_and_clear(self):
        self.post("/add", title="Apple")
        self.post("/add", title="Banana")
        self.post("/toggle/1")
        self.assertNotIn(b"Apple", self.client.get("/?show=active").data)
        self.assertNotIn(b"Banana", self.client.get("/?show=done").data)
        self.post("/clear")
        self.assertEqual(self.rows(), [("Banana", 0, "")])

    def test_rejects_post_without_token(self):
        response = self.client.post("/add", data={"title": "Spam"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.rows(), [])

    def test_escapes_html(self):
        page = self.post("/add", title="<script>x</script>").data
        self.assertNotIn(b"<script>x", page)

    def test_upgrades_old_database(self):
        todo.query("DROP TABLE tasks")
        todo.query("CREATE TABLE tasks (id INTEGER PRIMARY KEY, "
                   "title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0)")
        todo.query("INSERT INTO tasks (title) VALUES ('Old task')")
        todo.init_db()
        self.assertEqual(self.rows(), [("Old task", 0, "")])


if __name__ == "__main__":
    unittest.main()
