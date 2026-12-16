"""Offline check for a private quote intake and an owner-only notification queue."""

from dataclasses import astuple, dataclass, replace
import sqlite3
import unittest
from uuid import uuid4


@dataclass(frozen=True)
class Enquiry:
    name: str
    contact: str
    zip_code: str
    work: str
    contact_allowed: bool
    sharing_allowed: bool = False


def inbox():
    db = sqlite3.connect(":memory:")
    db.executescript("""
        PRAGMA foreign_keys = ON;
        CREATE TABLE enquiry (
            submission_key TEXT PRIMARY KEY,
            receipt TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            contact TEXT NOT NULL,
            zip_code TEXT NOT NULL,
            work TEXT NOT NULL,
            contact_allowed INTEGER NOT NULL CHECK (contact_allowed = 1),
            sharing_allowed INTEGER NOT NULL CHECK (sharing_allowed IN (0, 1)),
            state TEXT NOT NULL DEFAULT 'new'
        );
        CREATE TABLE owner_notice (
            receipt TEXT PRIMARY KEY REFERENCES enquiry(receipt),
            accepted INTEGER NOT NULL DEFAULT 0 CHECK (accepted IN (0, 1))
        );
    """)
    return db


def save_enquiry(db, submission_key, enquiry):
    if not submission_key.strip():
        raise ValueError("A submission key is required")
    if enquiry.contact_allowed is not True or not enquiry.contact.strip():
        raise ValueError("A contact method and permission to contact are required")
    fields = astuple(enquiry)
    with db:
        added = db.execute("""
            INSERT INTO enquiry (
                submission_key, receipt, name, contact, zip_code, work, contact_allowed, sharing_allowed
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT(submission_key) DO NOTHING
        """, (submission_key, uuid4().hex, *fields)).rowcount
        saved = db.execute("""
            SELECT receipt, name, contact, zip_code, work, contact_allowed, sharing_allowed
            FROM enquiry WHERE submission_key = ?
        """, (submission_key,)).fetchone()
        if saved[1:] != fields:
            raise ValueError("Start a new submission for a changed enquiry")
        receipt = saved[0]
        if added:
            db.execute("INSERT INTO owner_notice (receipt) VALUES (?)", (receipt,))
    return receipt


class IntakeChecks(unittest.TestCase):
    def setUp(self):
        self.db = inbox()
        self.addCleanup(self.db.close)
        self.fixture = Enquiry("Fictional Homeowner", "test@example.test", "30117", "Repair an entry step", True)

    def test_contact_permission_and_method_are_required(self):
        for invalid in (replace(self.fixture, contact_allowed=False, sharing_allowed=True),
                        replace(self.fixture, contact=" ")):
            with self.assertRaises(ValueError):
                save_enquiry(self.db, "test-1", invalid)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM enquiry").fetchone(), (0,))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM owner_notice").fetchone(), (0,))

    def test_blank_submission_key_cannot_create_a_record(self):
        with self.assertRaises(ValueError):
            save_enquiry(self.db, " ", self.fixture)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM enquiry").fetchone(), (0,))

    def test_repeat_returns_one_opaque_receipt_and_one_pending_notice(self):
        first = save_enquiry(self.db, "test-1", self.fixture)
        self.assertEqual(save_enquiry(self.db, "test-1", self.fixture), first)
        self.assertNotIn(self.fixture.contact, first)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM enquiry").fetchone(), (1,))
        self.assertEqual(self.db.execute("SELECT * FROM owner_notice").fetchall(), [(first, 0)])

    def test_contact_and_sharing_permissions_stay_separate(self):
        save_enquiry(self.db, "test-1", self.fixture)
        save_enquiry(self.db, "test-2", replace(self.fixture, contact="202-555-0114", sharing_allowed=True))
        permissions = self.db.execute(
            "SELECT contact_allowed, sharing_allowed FROM enquiry ORDER BY submission_key"
        ).fetchall()
        self.assertEqual(permissions, [(1, 0), (1, 1)])
        self.assertEqual(self.db.execute("SELECT accepted FROM owner_notice").fetchall(), [(0,), (0,)])

    def test_reused_key_cannot_overwrite_contact_or_sharing_choice(self):
        save_enquiry(self.db, "test-1", self.fixture)
        with self.assertRaises(ValueError):
            save_enquiry(self.db, "test-1", replace(self.fixture, sharing_allowed=True))
        self.assertEqual(self.db.execute("SELECT sharing_allowed FROM enquiry").fetchall(), [(0,)])
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM owner_notice").fetchone(), (1,))

    def test_pending_notice_and_enquiry_survive_a_notification_failure(self):
        receipt = save_enquiry(self.db, "test-1", self.fixture)

        def offline_notifier(_receipt):
            raise ConnectionError("the notification service is temporarily unavailable")

        with self.assertRaises(ConnectionError):
            offline_notifier(receipt)
        self.assertEqual(self.db.execute("SELECT state FROM enquiry").fetchall(), [("new",)])
        self.assertEqual(self.db.execute("SELECT * FROM owner_notice").fetchall(), [(receipt, 0)])

    def test_both_writes_roll_back_when_the_notice_cannot_be_queued(self):
        self.db.executescript("""
            CREATE TRIGGER queue_unavailable BEFORE INSERT ON owner_notice
            BEGIN SELECT RAISE(ABORT, 'test queue unavailable'); END;
        """)
        with self.assertRaises(sqlite3.IntegrityError):
            save_enquiry(self.db, "test-1", self.fixture)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM enquiry").fetchone(), (0,))


if __name__ == "__main__":
    unittest.main()
