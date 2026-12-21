import pytest

from project.factory import create_app
from project.services.program import CINEMA_API_URL, CINEMA_PAGE_URL

CINEMA_ID = "4711"

CINEMA_PAGE = (
    "<html><body>"
    f'<div data-role="alice-cinema-widget" data-cinema-id="{CINEMA_ID}"></div>'
    "</body></html>"
)

SCHEDULE = {
    "movies": [
        {"id": 1, "title": "Zoomania 2"},
        {"id": 2, "title": "Avatar"},
        {"id": 3, "title": ""},
    ],
    "showtimes": [
        # 20:00 and 17:00 in Europe/Berlin (CET)
        {"movie": {"id": 1}, "showtime": "2026-11-20T19:00:00Z"},
        {"movie": {"id": 1}, "showtime": "2026-11-20T16:00:00Z"},
        {"movie": {"id": 2}, "showtime": "2026-11-20T19:15:00Z"},
        # 00:30 on the next day in Europe/Berlin
        {"movie": {"id": 2}, "showtime": "2026-11-20T23:30:00Z"},
        # movies without a title or unknown to the movie list are skipped
        {"movie": {"id": 3}, "showtime": "2026-11-20T19:00:00Z"},
        {"movie": {"id": 99}, "showtime": "2026-11-20T19:00:00Z"},
    ],
}


@pytest.fixture
def app():
    app = create_app()
    app.config["TESTING"] = True
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def cinema(requests_mock):
    """Mocks the programme source for the city "goslar"."""
    requests_mock.get(CINEMA_PAGE_URL.format(city="goslar"), text=CINEMA_PAGE)
    requests_mock.get(CINEMA_API_URL.format(cinema_id=CINEMA_ID), json=SCHEDULE)
    return requests_mock
