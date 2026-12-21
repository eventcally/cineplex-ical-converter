import os
from datetime import date

import icalendar

from project.presentation.web.ical import build_calendar
from project.services.program import MovieShowtimes, Program, ProgramDay

PROGRAM = Program(
    city="goslar",
    url="https://www.cineplex.de/goslar/programm",
    days=[
        ProgramDay(
            date=date(2026, 11, 20),
            movies=[
                MovieShowtimes(name="Avatar", times=["20:15"]),
                MovieShowtimes(name="Zoomania 2", times=["17:00", "20:00"]),
            ],
        ),
        ProgramDay(
            date=date(2026, 11, 21),
            movies=[MovieShowtimes(name="Avatar", times=["00:30"])],
        ),
    ],
)


def test_build_calendar():
    data = build_calendar(PROGRAM)

    # All-day events: without VALUE=DATE clients read DTSTART as a date-time.
    assert b"DTSTART;VALUE=DATE:20261120\r\n" in data

    cal = icalendar.Calendar.from_ical(data)

    assert cal["x-wr-calname"] == "Cineplex goslar"
    assert cal["x-wr-timezone"] == "Europe/Berlin"
    assert [tz["tzid"] for tz in cal.walk("VTIMEZONE")] == ["Europe/Berlin"]

    first, second = cal.walk("VEVENT")

    assert first["summary"] == "Kinoprogramm"
    assert first["dtstart"].to_ical() == b"20261120"
    assert first["uid"] == "https://www.cineplex.de/goslar/programm#2026-11-20"
    assert first["url"] == "https://www.cineplex.de/goslar/programm"
    assert first["description"] == os.linesep.join(
        [
            "Avatar | Zoomania 2",
            "",
            "Avatar",
            "20:15",
            "",
            "Zoomania 2",
            "17:00 20:00",
            "",
        ]
    )

    # A day with a single movie has no overview line.
    assert second["dtstart"].to_ical() == b"20261121"
    assert second["description"] == os.linesep.join(["Avatar", "00:30", ""])
