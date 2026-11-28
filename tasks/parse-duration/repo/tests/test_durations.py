from durations import parse_duration


def test_hours_minutes():
    assert parse_duration("1h30m") == 5400
    assert parse_duration("45m") == 2700
