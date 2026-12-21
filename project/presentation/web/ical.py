import os
from datetime import datetime, timedelta

import icalendar

from project.services.program import TIMEZONE, Program, ProgramDay


def _timezone_component() -> icalendar.Timezone:
    tzc = icalendar.Timezone()
    tzc.add("tzid", TIMEZONE)
    tzc.add("x-lic-location", TIMEZONE)

    tzs = icalendar.TimezoneStandard()
    tzs.add("tzname", "CET")
    tzs.add("dtstart", datetime(1970, 10, 25, 3, 0, 0))
    tzs.add("rrule", {"freq": "yearly", "bymonth": 10, "byday": "-1su"})
    tzs.add("TZOFFSETFROM", timedelta(hours=2))
    tzs.add("TZOFFSETTO", timedelta(hours=1))

    tzd = icalendar.TimezoneDaylight()
    tzd.add("tzname", "CEST")
    tzd.add("dtstart", datetime(1970, 3, 29, 2, 0, 0))
    tzd.add("rrule", {"freq": "yearly", "bymonth": 3, "byday": "-1su"})
    tzd.add("TZOFFSETFROM", timedelta(hours=1))
    tzd.add("TZOFFSETTO", timedelta(hours=2))

    tzc.add_component(tzs)
    tzc.add_component(tzd)
    return tzc


def _description(day: ProgramDay) -> str:
    items = []

    if len(day.movies) > 1:
        items.append(" | ".join(movie.name for movie in day.movies))
        items.append("")

    for movie in day.movies:
        items.append(movie.name)
        items.append(" ".join(movie.times))
        items.append("")

    return os.linesep.join(items)


def build_calendar(program: Program) -> bytes:
    """The programme as an iCalendar document: one all-day event per day."""
    cal = icalendar.Calendar()
    cal.add("prodid", "-//eventcally//github.com/eventcally/cineplex-ical-converter//")
    cal.add("version", "2.0")
    cal.add("x-wr-timezone", TIMEZONE)
    cal.add("x-wr-calname", f"Cineplex {program.city}")
    cal.add_component(_timezone_component())

    for day in program.days:
        event = icalendar.Event()
        event.add("dtstart", day.date)
        # The UID is what calendar clients match on: keep it stable.
        event.add("uid", f"{program.url}#{day.date.isoformat()}")
        event.add("summary", "Kinoprogramm")
        event.add("description", _description(day))
        event.add("url", program.url)
        cal.add_component(event)

    return cal.to_ical()
