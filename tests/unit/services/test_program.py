from datetime import date

import pytest
import requests

from project.services.program import (
    CINEMA_API_URL,
    CINEMA_PAGE_URL,
    CinemaNotFoundError,
    InvalidCityError,
    MovieShowtimes,
    ProgramDay,
    UpstreamError,
    get_program,
    normalize_city,
)
from tests.conftest import CINEMA_ID


def test_get_program_groups_showtimes_by_local_day(cinema):
    program = get_program("goslar")

    assert program.city == "goslar"
    assert program.url == "https://www.cineplex.de/goslar/programm"
    assert program.days == [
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
    ]


def test_get_program_normalizes_the_city(cinema):
    assert get_program("  Goslar ").city == "goslar"


@pytest.mark.parametrize(
    "city", ["", "../etc", "gos lar", "goslar/", "-goslar", "a--b"]
)
def test_normalize_city_rejects_non_slugs(city):
    with pytest.raises(InvalidCityError):
        normalize_city(city)


def test_normalize_city_accepts_hyphenated_slugs():
    assert normalize_city("Bad-Kreuznach") == "bad-kreuznach"


def test_unknown_city_page_is_not_found(requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="nowhere"), status_code=404)

    with pytest.raises(CinemaNotFoundError):
        get_program("nowhere")


def test_page_without_widget_is_not_found(requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="goslar"), text="<html></html>")

    with pytest.raises(CinemaNotFoundError):
        get_program("goslar")


def test_failing_page_is_an_upstream_error(requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="goslar"), status_code=503)

    with pytest.raises(UpstreamError):
        get_program("goslar")


def test_connection_error_is_an_upstream_error(requests_mock):
    requests_mock.get(
        CINEMA_PAGE_URL.format(city="goslar"), exc=requests.ConnectionError
    )

    with pytest.raises(UpstreamError):
        get_program("goslar")


def test_failing_api_is_an_upstream_error(cinema):
    cinema.get(CINEMA_API_URL.format(cinema_id=CINEMA_ID), status_code=500)

    with pytest.raises(UpstreamError):
        get_program("goslar")


def test_api_without_json_is_an_upstream_error(cinema):
    cinema.get(CINEMA_API_URL.format(cinema_id=CINEMA_ID), text="<html>")

    with pytest.raises(UpstreamError):
        get_program("goslar")


def test_unexpected_api_shape_is_an_upstream_error(cinema):
    cinema.get(CINEMA_API_URL.format(cinema_id=CINEMA_ID), json={"movies": []})

    with pytest.raises(UpstreamError):
        get_program("goslar")
