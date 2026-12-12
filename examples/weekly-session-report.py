"""Build a closed weekly report from fictional, server-recorded attendance."""

import json
import unittest
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from statistics import median


def require_identifier(value, field):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{field} must be a nonempty string without surrounding spaces")


def require_utc(value, field):
    if not isinstance(value, datetime) or value.utcoffset() != timedelta(0):
        raise ValueError(f"{field} must be a timezone-aware UTC datetime")


@dataclass(frozen=True)
class SessionStart:
    id: str
    started_at: datetime

    def __post_init__(self):
        require_identifier(self.id, "session id")
        require_utc(self.started_at, "started_at")


@dataclass(frozen=True)
class Visit:
    id: str
    joined_at: datetime
    left_at: datetime | None = None
    member_id: str | None = None

    def __post_init__(self):
        require_identifier(self.id, "visit id")
        if self.member_id is not None:
            require_identifier(self.member_id, "member_id")
        require_utc(self.joined_at, "joined_at")
        if self.left_at is not None:
            require_utc(self.left_at, "left_at")


def canonical_records(values, record_type, name):
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise TypeError(f"{name} must be a sequence of {record_type.__name__} records")
    by_id = {}
    for value in values:
        if not isinstance(value, record_type):
            raise TypeError(f"{name} must contain {record_type.__name__} records")
        original = by_id.setdefault(value.id, value)
        if original != value:
            raise ValueError(f"{name} contains conflicting records for one id")
    return by_id.values()


def weekly_report(starts, visits, week_start):
    """Take canonical UTC records for the report week and the preceding week."""
    require_utc(week_start, "week_start")
    session_starts = canonical_records(starts, SessionStart, "starts")
    admitted_visits = canonical_records(visits, Visit, "visits")
    week_end = week_start + timedelta(days=7)
    previous_start = week_start - timedelta(days=7)
    session_count = sum(week_start <= session.started_at < week_end for session in session_starts)
    week_visits = [
        visit for visit in admitted_visits
        if week_start <= visit.joined_at < week_end
    ]
    previous_members = {
        visit.member_id for visit in admitted_visits
        if visit.member_id and previous_start <= visit.joined_at < week_start
    }
    current_members = {visit.member_id for visit in week_visits if visit.member_id}
    stays = [
        (visit.left_at - visit.joined_at).total_seconds() / 60
        for visit in week_visits
        if visit.left_at is not None and visit.joined_at <= visit.left_at < week_end
    ]
    returning = len(previous_members & current_members)
    return {
        "sessions_started": session_count,
        "joins": len(week_visits),
        "median_stay_minutes": median(stays) if stays else None,
        "completed_stays": len(stays),
        "returning_members": returning if current_members or not week_visits else None,
        "known_members": len(current_members),
    }


def utc(day_and_time):
    return datetime.fromisoformat(f"2026-{day_and_time}+00:00")


WEEK = utc("11-30T00:00")
FIRST_START = SessionStart("room-1", WEEK)
SECOND_START = SessionStart("room-2", utc("12-04T12:00"))
VISIT_A = Visit("visit-a", WEEK, utc("11-30T00:15"), "member-a")
VISIT_B = Visit("visit-b", SECOND_START.started_at, utc("12-04T12:45"), "member-b")
RETURN = Visit("visit-c", utc("12-06T23:56"), utc("12-07T00:00"), "member-a")
ANONYMOUS = Visit("visit-d", utc("12-05T11:00"))
BEFORE = Visit("visit-e", utc("11-29T23:50"), WEEK, "member-a")
OLDER = Visit("visit-f", utc("11-22T18:00"), member_id="member-b")

SAMPLE_STARTS = [FIRST_START, FIRST_START, SECOND_START]
SAMPLE_VISITS = [VISIT_A, VISIT_A, VISIT_B, RETURN, ANONYMOUS, BEFORE, OLDER]


class ReportTests(unittest.TestCase):
    def test_fixture_totals(self):
        self.assertEqual(weekly_report(SAMPLE_STARTS, SAMPLE_VISITS, WEEK), {
            "sessions_started": 2,
            "joins": 4,
            "median_stay_minutes": 30,
            "completed_stays": 2,
            "returning_members": 1,
            "known_members": 2,
        })

    def test_boundary(self):
        other_week = utc("12-07T00:00")
        starts = [FIRST_START, SessionStart("room-3", other_week)]
        visits = [VISIT_A, BEFORE, Visit("visit-g", other_week)]
        report = weekly_report(starts, visits, WEEK)
        self.assertEqual((report["sessions_started"], report["joins"]), (1, 1))

    def test_delivery_retry_versus_rejoin(self):
        report = weekly_report(
            [FIRST_START, FIRST_START], [VISIT_A, VISIT_A, RETURN, BEFORE], WEEK,
        )
        self.assertEqual((report["sessions_started"], report["joins"]), (1, 2))
        self.assertEqual(report["returning_members"], 1)

    def test_duration_requires_a_valid_completion_before_cutoff(self):
        reversed_times = Visit("visit-h", utc("12-02T12:30"), utc("12-02T12:00"))
        report = weekly_report([], [ANONYMOUS, RETURN, reversed_times], WEEK)
        self.assertEqual(report["joins"], 3)
        self.assertEqual(report["completed_stays"], 0)
        self.assertIsNone(report["median_stay_minutes"])

    def test_anonymous_visits_have_no_return_claim(self):
        report = weekly_report([], [ANONYMOUS], WEEK)
        self.assertEqual(report["known_members"], 0)
        self.assertIsNone(report["returning_members"])

    def test_return_compares_the_immediately_previous_week(self):
        report = weekly_report([], [VISIT_B, OLDER], WEEK)
        self.assertEqual(report["known_members"], 1)
        self.assertEqual(report["returning_members"], 0)


    def test_invalid_inputs_explain_what_to_supply(self):
        with self.assertRaisesRegex(TypeError, "starts must be a sequence"):
            weekly_report(None, [], WEEK)
        with self.assertRaisesRegex(TypeError, "visits must contain Visit"):
            weekly_report([], [FIRST_START], WEEK)
        with self.assertRaisesRegex(ValueError, "week_start must be a timezone-aware UTC"):
            weekly_report([], [], datetime(2026, 11, 30))
        with self.assertRaisesRegex(ValueError, "joined_at must be a timezone-aware UTC"):
            Visit("bad", "2026-11-30T00:00Z")
        with self.assertRaisesRegex(ValueError, "left_at must be a timezone-aware UTC"):
            Visit("bad", WEEK, datetime.fromisoformat("2026-11-30T03:00+02:00"))
        with self.assertRaisesRegex(ValueError, "session id must be a nonempty string"):
            SessionStart("", WEEK)
        with self.assertRaisesRegex(ValueError, "visit id must be a nonempty string"):
            Visit(None, WEEK)
        with self.assertRaisesRegex(ValueError, "member_id must be a nonempty string"):
            Visit("visit", WEEK, member_id=" ")
        with self.assertRaisesRegex(ValueError, "visits contains conflicting records"):
            weekly_report([], [VISIT_A, Visit(VISIT_A.id, WEEK)], WEEK)


if __name__ == "__main__":
    result = unittest.main(exit=False).result
    if not result.wasSuccessful():
        raise SystemExit(1)
    print(json.dumps(weekly_report(SAMPLE_STARTS, SAMPLE_VISITS, WEEK), indent=2))
