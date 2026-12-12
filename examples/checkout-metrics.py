"""Exercise two checkout metrics using fictional backend facts in memory."""

from contextlib import closing
import json
import sqlite3


SCHEMA = """
CREATE TABLE checkout_intents (
    checkout_id TEXT PRIMARY KEY NOT NULL,
    started_at INTEGER NOT NULL,
    environment TEXT NOT NULL CHECK (environment IN ('live', 'test')),
    analytics_allowed INTEGER NOT NULL CHECK (analytics_allowed IN (0, 1))
);

CREATE TABLE payment_receipts (
    receipt_id TEXT PRIMARY KEY NOT NULL,
    checkout_id TEXT NOT NULL,
    confirmed_at INTEGER NOT NULL,
    environment TEXT NOT NULL CHECK (environment IN ('live', 'test')),
    first_positive_payment INTEGER NOT NULL CHECK (first_positive_payment IN (0, 1))
);
"""


def report(db, start, end, cutoff):
    started, confirmed = db.execute(
        """
        SELECT COUNT(*), COALESCE(SUM(EXISTS (
            SELECT 1
            FROM payment_receipts AS receipt
            WHERE receipt.checkout_id = intent.checkout_id
              AND receipt.environment = 'live'
              AND receipt.first_positive_payment = 1
              AND receipt.confirmed_at >= intent.started_at
              AND receipt.confirmed_at < :cutoff
        )), 0)
        FROM checkout_intents AS intent
        WHERE intent.environment = 'live'
          AND intent.analytics_allowed = 1
          AND intent.started_at >= :start
          AND intent.started_at < :end
          AND intent.started_at < :cutoff
        """,
        {"start": start, "end": end, "cutoff": cutoff},
    ).fetchone()
    return {"checkout_started": started, "payment_confirmed": confirmed}


def exercise(db):
    db.executescript(SCHEMA)
    insert_intent = "INSERT INTO checkout_intents VALUES (?, ?, ?, ?) ON CONFLICT DO NOTHING"
    insert_receipt = "INSERT INTO payment_receipts VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING"

    def check(label, expected, cutoff=170):
        counts = report(db, start=100, end=150, cutoff=cutoff)
        assert counts == dict(zip(("checkout_started", "payment_confirmed"), expected)), (label, counts)
        print(f"PASS {label} {json.dumps(counts)}")

    # A demo success shown in the browser supplies no backend facts.
    check("browser demo only", (0, 0))
    db.execute(insert_intent, ("sandbox", 100, "test", 1))
    db.execute(insert_receipt, ("sandbox-receipt", "sandbox", 101, "test", 1))
    check("sandbox kept out of live metrics", (0, 0))

    receipt = ("first-receipt", "first", 109, "live", 1)
    db.executemany(insert_receipt, [receipt, receipt])
    check("receipt awaiting its checkout", (0, 0))
    intent = ("first", 100, "live", 1)
    db.executemany(insert_intent, [intent, intent])
    db.execute(insert_receipt, ("second-notice", "first", 109, "live", 1))
    check("linked checkout and first payment counted once after replay", (1, 1))

    db.execute(insert_intent, ("pending", 110, "live", 1))
    db.executemany(insert_receipt, [
        ("test-only", "pending", 112, "test", 1),
        ("no-first-charge", "pending", 113, "live", 0),
        ("before-checkout", "pending", 109, "live", 1),
    ])
    check("checkout with only ineligible receipts", (2, 1))

    db.execute(insert_intent, ("declined-analytics", 115, "live", 0))
    db.execute(insert_receipt, ("declined-receipt", "declined-analytics", 117, "live", 1))
    check("opted-out checkout excluded", (2, 1))

    db.execute(insert_intent, ("withdrawn", 119, "live", 1))
    db.execute(insert_receipt, ("withdrawn-receipt", "withdrawn", 120, "live", 1))
    check("before consent withdrawal", (3, 2))
    db.execute(
        "UPDATE checkout_intents SET analytics_allowed = 0 WHERE checkout_id = ?", ("withdrawn",)
    )
    check("after consent withdrawal", (2, 1))

    db.execute(insert_intent, ("end-boundary", 150, "live", 1))
    db.execute(insert_receipt, ("end-receipt", "end-boundary", 151, "live", 1))
    db.execute(insert_receipt, ("later-receipt", "pending", 170, "live", 1))
    check("cutoff excludes receipts at its boundary", (2, 1))
    check("later read counts the payment in the original checkout cohort", (2, 2), cutoff=171)


if __name__ == "__main__":
    with closing(sqlite3.connect(":memory:")) as database:
        exercise(database)
