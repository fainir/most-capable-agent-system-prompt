"""Check workspace access against fictional, already reconciled billing facts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PaidTerm:
    starts_at: int
    paid_through: int
    live: bool

    def __post_init__(self):
        if type(self.starts_at) is not int or type(self.paid_through) is not int:
            raise ValueError("Paid term timestamps must be integers")
        if self.starts_at >= self.paid_through:
            raise ValueError("A paid term must end after it starts")
        if type(self.live) is not bool:
            raise ValueError("A paid term must specify a boolean environment flag")


def has_paid_access(term, at, *, access_ends_at=None):
    """Read the current paid term and any earlier end set by the billing policy."""
    if term is not None and not isinstance(term, PaidTerm):
        raise ValueError("Expected a reconciled paid term")
    if type(at) is not int or (access_ends_at is not None and type(access_ends_at) is not int):
        raise ValueError("Access timestamps must be integers")
    if term is None or not term.live:
        return False

    end = term.paid_through
    if access_ends_at is not None:
        end = min(end, access_ends_at)
    return term.starts_at <= at < end


def check_rejection(label, evaluate, expected_error=ValueError):
    try:
        evaluate()
    except expected_error:
        print(f"PASS {label}")
    else:
        raise AssertionError(label)


def main():
    first_term = PaidTerm(100, 200, live=True)
    renewed_term = PaidTerm(200, 300, live=True)
    test_term = PaidTerm(100, 200, live=False)

    cases = [
        ("checkout returned with no verified paid term", None, 100, None, False),
        ("sandbox term excluded from live access", test_term, 150, None, False),
        ("first paid term opens at its start", first_term, 100, None, True),
        ("scheduled cancellation keeps remaining paid access", first_term, 199, 200, True),
        ("scheduled cancellation ends access at the boundary", first_term, 200, 200, False),
        ("failed renewal leaves access through the original term", first_term, 199, None, True),
        ("failed renewal gives no access after the original term", first_term, 200, None, False),
        ("confirmed paid renewal opens the next term", renewed_term, 200, None, True),
        ("future paid term has not started", renewed_term, 199, None, False),
        ("confirmed earlier access end takes effect", first_term, 175, 175, False),
    ]

    for label, term, at, access_ends_at, expected in cases:
        actual = has_paid_access(term, at, access_ends_at=access_ends_at)
        assert actual == expected, (label, actual, expected)
        print(f"PASS {label} ({'paid access' if actual else 'no paid access'})")

    check_rejection("missing environment rejected", lambda: PaidTerm(100, 200), TypeError)
    check_rejection("invalid environment rejected", lambda: PaidTerm(100, 200, live=None))
    check_rejection("invalid term timestamp rejected", lambda: PaidTerm(None, 200, live=True))
    check_rejection("reversed term rejected", lambda: PaidTerm(200, 100, live=True))
    check_rejection("unrecognized billing record rejected", lambda: has_paid_access({}, 150))
    check_rejection("invalid access end rejected", lambda: has_paid_access(first_term, 150, access_ends_at=[]))


if __name__ == "__main__":
    main()
