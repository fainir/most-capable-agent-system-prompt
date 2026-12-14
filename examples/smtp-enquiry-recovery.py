"""Rehearse contact-form delivery against a loopback SMTP fixture."""

from contextlib import closing, contextmanager
from email.message import EmailMessage
from hashlib import sha256
from pathlib import Path
import smtplib
from socketserver import StreamRequestHandler, ThreadingTCPServer
import sqlite3
from tempfile import TemporaryDirectory
from threading import Event, Thread
import unittest


def open_queue(path):
    db = sqlite3.connect(path)
    db.execute("""
        CREATE TABLE IF NOT EXISTS enquiry (
            reference TEXT PRIMARY KEY,
            body TEXT NOT NULL,
            state TEXT NOT NULL DEFAULT 'pending'
        )
    """)
    return db


def capture(db, reference, body):
    with db:
        db.execute(
            "INSERT INTO enquiry(reference, body) VALUES (?, ?) ON CONFLICT(reference) DO NOTHING",
            (reference, body),
        )
        saved = db.execute("SELECT body FROM enquiry WHERE reference = ?", (reference,)).fetchone()
        if saved != (body,):
            raise ValueError("This reference already belongs to a different enquiry.")


def send_to_fixture(reference, body, port):
    message = EmailMessage()
    message["From"] = "contact@example.invalid"
    message["To"] = "team@example.invalid"
    message["Subject"] = "Fictional contact enquiry"
    digest = sha256(reference.encode()).hexdigest()
    message["Message-ID"] = f"<{digest}@example.invalid>"
    message.set_content(body)

    client = smtplib.SMTP(timeout=0.4)
    try:
        try:
            reply, _ = client.connect("127.0.0.1", port)
        except (OSError, smtplib.SMTPServerDisconnected):
            return "pending"
        if reply != 220:
            return "pending" if 400 <= reply < 500 else "needs_review"
        try:
            refused = client.send_message(message)
        except smtplib.SMTPResponseException as error:
            return "pending" if 400 <= error.smtp_code < 500 else "needs_review"
        except (OSError, smtplib.SMTPException):
            # The peer may already have accepted the message.
            return "needs_review"
        return "needs_review" if refused else "smtp_accepted"
    finally:
        client.close()


def attempt(db, reference, port):
    with db:
        claimed = db.execute("""
            UPDATE enquiry SET state = 'needs_review'
            WHERE reference = ? AND state = 'pending'
            RETURNING body
        """, (reference,)).fetchone()
    if claimed is None:
        return None
    state = send_to_fixture(reference, claimed[0], port)
    with db:
        db.execute("UPDATE enquiry SET state = ? WHERE reference = ?", (state, reference))
    return state


class FixtureHandler(StreamRequestHandler):
    def handle(self):
        if self.server.mode == "silent_greeting":
            self.server.finished.wait(2)
            return
        self.wfile.write(b"220 localhost fixture\r\n")
        for line in self.rfile:
            if line.partition(b" ")[0].strip().upper() == b"DATA":
                self.wfile.write(b"354 Send the message\r\n")
                data = []
                for part in self.rfile:
                    if part == b".\r\n":
                        break
                    data.append(part)
                else:
                    return
                payload = b"".join(data)
                self.server.attempted.append(payload)
                if self.server.mode == "temporary_rejection":
                    self.wfile.write(b"451 Try later\r\n")
                    continue
                self.server.accepted.append(payload)
                if self.server.mode == "lost_ack":
                    return
            self.wfile.write(b"250 OK\r\n")


class FixtureServer(ThreadingTCPServer):
    daemon_threads = True


@contextmanager
def smtp_fixture(mode):
    with FixtureServer(("127.0.0.1", 0), FixtureHandler) as server:
        server.mode = mode
        server.attempted = []
        server.accepted = []
        server.finished = Event()
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.finished.set()
            server.shutdown()
            thread.join()


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "enquiries.sqlite"
        self.reference = "enquiry-1"
        self.body = "Please quote the fictional website enquiry."
        with closing(open_queue(self.path)) as db:
            capture(db, self.reference, self.body)

    def rows(self, db):
        return db.execute("SELECT reference, body, state FROM enquiry").fetchall()

    def test_timeout_before_greeting_survives_reopening_queue(self):
        with closing(open_queue(self.path)) as db, smtp_fixture("silent_greeting") as smtp:
            self.assertEqual(attempt(db, self.reference, smtp.server_address[1]), "pending")
            self.assertEqual(smtp.attempted, [])
        with closing(open_queue(self.path)) as db, smtp_fixture("accept") as smtp:
            capture(db, self.reference, self.body)
            self.assertEqual(self.rows(db), [(self.reference, self.body, "pending")])
            self.assertEqual(attempt(db, self.reference, smtp.server_address[1]), "smtp_accepted")
            self.assertIsNone(attempt(db, self.reference, smtp.server_address[1]))
            self.assertEqual(len(smtp.accepted), 1)
            self.assertIn(self.body.encode(), smtp.accepted[0])
            self.assertEqual(self.rows(db), [(self.reference, self.body, "smtp_accepted")])

    def test_temporary_rejection_retries_with_the_same_message(self):
        with closing(open_queue(self.path)) as db, smtp_fixture("temporary_rejection") as smtp:
            self.assertEqual(attempt(db, self.reference, smtp.server_address[1]), "pending")
            self.assertEqual(smtp.accepted, [])
            rejected = smtp.attempted[0]
        with closing(open_queue(self.path)) as db, smtp_fixture("accept") as smtp:
            self.assertEqual(attempt(db, self.reference, smtp.server_address[1]), "smtp_accepted")
            self.assertEqual(smtp.accepted, [rejected])

    def test_lost_ack_stores_enquiry_with_no_second_send(self):
        with closing(open_queue(self.path)) as db, smtp_fixture("lost_ack") as smtp:
            self.assertEqual(attempt(db, self.reference, smtp.server_address[1]), "needs_review")
            self.assertEqual(len(smtp.accepted), 1)
        with closing(open_queue(self.path)) as db, smtp_fixture("accept") as smtp:
            self.assertEqual(self.rows(db), [(self.reference, self.body, "needs_review")])
            self.assertIsNone(attempt(db, self.reference, smtp.server_address[1]))
            self.assertEqual(smtp.attempted, [])

    def test_same_reference_cannot_replace_the_saved_body(self):
        with closing(open_queue(self.path)) as db:
            capture(db, self.reference, self.body)
            with self.assertRaisesRegex(ValueError, "different enquiry"):
                capture(db, self.reference, "A different fictional enquiry.")
            self.assertEqual(self.rows(db), [(self.reference, self.body, "pending")])


if __name__ == "__main__":
    unittest.main()
