"""The cinema programme of one Cineplex city.

cineplex.de answers headless requests with a Cloudflare challenge, so the data comes
from kino.de (Ströer), which mirrors the Cineplex showtimes: the cinema page resolves
the city slug to Ströer's cinema id, the widget's JSON API returns movies and showtimes.
"""

import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

import requests
from bs4 import BeautifulSoup

DEFAULT_CITY = "goslar"
# A kino.de / cineplex.de city slug, e.g. "goslar" or "bad-kreuznach".
CITY_PATTERN = r"^[a-z0-9]+(?:-[a-z0-9]+)*$"
TIMEZONE = "Europe/Berlin"

CINEMA_PAGE_URL = "https://www.kino.de/kinoprogramm/stadt/{city}/kino/cineplex-{city}/"
CINEMA_API_URL = "https://kntkapi.apps.stroeermb.de/api/cinema/{cinema_id}/"

_TIMEOUT_SECONDS = 20
_city_re = re.compile(CITY_PATTERN)
_berlin = ZoneInfo(TIMEZONE)


class InvalidCityError(ValueError):
    """The city is not a valid slug."""


class CinemaNotFoundError(Exception):
    """There is no Cineplex cinema for the city."""


class UpstreamError(Exception):
    """The programme source failed or answered in an unexpected shape."""


@dataclass(frozen=True)
class MovieShowtimes:
    name: str
    times: list[str]  # "HH:MM" in Europe/Berlin, sorted


@dataclass(frozen=True)
class ProgramDay:
    date: date
    movies: list[MovieShowtimes]  # sorted by name


@dataclass(frozen=True)
class Program:
    city: str
    url: str  # the programme page on cineplex.de
    days: list[ProgramDay]  # sorted by date


def normalize_city(city: str) -> str:
    """The city as a slug; raises `InvalidCityError` if it is none."""
    slug = city.strip().lower()
    if not _city_re.match(slug):
        raise InvalidCityError(f"Invalid city: {city!r}")
    return slug


def _fetch(url: str) -> requests.Response:
    try:
        return requests.get(url, timeout=_TIMEOUT_SECONDS)
    except requests.RequestException as e:
        raise UpstreamError(f"Request failed: {url}") from e


def get_cinema_id(city: str) -> str:
    response = _fetch(CINEMA_PAGE_URL.format(city=city))
    if response.status_code == 404:
        raise CinemaNotFoundError(f"No Cineplex cinema found for {city!r}")
    if not response.ok:
        raise UpstreamError(f"Cinema page answered {response.status_code}")

    doc = BeautifulSoup(response.content, "html.parser")
    widget = doc.find(attrs={"data-role": "alice-cinema-widget"})
    cinema_id = widget.get("data-cinema-id") if widget else None
    if not cinema_id:
        raise CinemaNotFoundError(f"No Cineplex cinema found for {city!r}")
    return cinema_id


def _fetch_schedule(cinema_id: str) -> dict:
    response = _fetch(CINEMA_API_URL.format(cinema_id=cinema_id))
    if not response.ok:
        raise UpstreamError(f"Cinema API answered {response.status_code}")
    try:
        return response.json()
    except ValueError as e:
        raise UpstreamError("Cinema API answered no JSON") from e


def _build_days(schedule: dict) -> list[ProgramDay]:
    movie_titles = {movie["id"]: movie["title"] for movie in schedule["movies"]}
    days: dict[date, dict[object, set[str]]] = {}

    for showtime in schedule["showtimes"]:
        movie_id = showtime["movie"]["id"]
        if not movie_titles.get(movie_id):
            continue

        local = (
            datetime.strptime(showtime["showtime"], "%Y-%m-%dT%H:%M:%SZ")
            .replace(tzinfo=timezone.utc)
            .astimezone(_berlin)
        )
        movies_at_day = days.setdefault(local.date(), {})
        movies_at_day.setdefault(movie_id, set()).add(local.strftime("%H:%M"))

    return [
        ProgramDay(
            date=day,
            movies=sorted(
                (
                    MovieShowtimes(name=movie_titles[movie_id], times=sorted(times))
                    for movie_id, times in movies_at_day.items()
                ),
                key=lambda movie: movie.name,
            ),
        )
        for day, movies_at_day in sorted(days.items())
    ]


def get_program(city: str) -> Program:
    """Load the programme of the Cineplex cinema in `city` (a slug or raw user input)."""
    city = normalize_city(city)
    schedule = _fetch_schedule(get_cinema_id(city))

    try:
        days = _build_days(schedule)
    except (KeyError, TypeError, ValueError) as e:
        raise UpstreamError("Cinema API answered in an unexpected shape") from e

    return Program(city=city, url=f"https://www.cineplex.de/{city}/programm", days=days)
