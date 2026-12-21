import pytest

from project.services.program import CINEMA_PAGE_URL

BROWSER_ACCEPT = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"


def _assert_feed(response):
    assert response.status_code == 200
    assert response.mimetype == "text/calendar"
    assert response.headers["Content-Disposition"] == (
        "attachment; filename=cineplex.ics"
    )
    assert b"BEGIN:VCALENDAR" in response.data
    assert b"SUMMARY:Kinoprogramm" in response.data


def test_ical(client, cinema):
    _assert_feed(client.get("/ical?city=goslar"))


def test_ical_defaults_to_goslar(client, cinema):
    _assert_feed(client.get("/ical"))


@pytest.mark.parametrize(
    "headers",
    [{}, {"Accept": "*/*"}, {"Accept": "text/calendar"}],
)
def test_index_keeps_serving_the_feed_to_calendar_clients(client, cinema, headers):
    response = client.get("/", headers=headers)

    _assert_feed(response)
    assert "Accept" in response.vary


def test_index_with_city_is_the_feed_even_for_browsers(client, cinema):
    _assert_feed(client.get("/?city=goslar", headers={"Accept": BROWSER_ACCEPT}))


def test_index_serves_the_shell_to_browsers(client):
    response = client.get("/", headers={"Accept": BROWSER_ACCEPT})

    assert response.status_code == 200
    assert response.mimetype == "text/html"
    assert "Accept" in response.vary
    html = response.get_data(as_text=True)
    assert '<div id="app"></div>' in html
    assert '{"bffBase": "/bff", "defaultCity": "goslar"}' in html


def test_ical_invalid_city(client):
    assert client.get("/ical?city=../x").status_code == 400


def test_ical_unknown_city(client, requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="nowhere"), status_code=404)

    assert client.get("/ical?city=nowhere").status_code == 404


def test_ical_upstream_error(client, requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="goslar"), status_code=503)

    assert client.get("/ical?city=goslar").status_code == 502
