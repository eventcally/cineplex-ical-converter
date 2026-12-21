from project.services.program import CINEMA_PAGE_URL


def test_program(client, cinema):
    response = client.get("/bff/program?city=goslar")

    assert response.status_code == 200
    assert response.json == {
        "city": "goslar",
        "url": "https://www.cineplex.de/goslar/programm",
        "ical_url": "http://localhost/ical?city=goslar",
        "days": [
            {
                "date": "2026-11-20",
                "movies": [
                    {"name": "Avatar", "times": ["20:15"]},
                    {"name": "Zoomania 2", "times": ["17:00", "20:00"]},
                ],
            },
            {
                "date": "2026-11-21",
                "movies": [{"name": "Avatar", "times": ["00:30"]}],
            },
        ],
    }


def test_program_defaults_to_goslar_and_normalizes(client, cinema):
    assert client.get("/bff/program").json["city"] == "goslar"
    assert client.get("/bff/program?city=%20Goslar").json["city"] == "goslar"


def test_program_ical_url_follows_the_forwarded_scheme(client, cinema):
    response = client.get("/bff/program", headers={"X-Forwarded-Proto": "https"})

    assert response.json["ical_url"] == "https://localhost/ical?city=goslar"


def test_program_invalid_city(client):
    response = client.get("/bff/program?city=../x")

    assert response.status_code == 422
    assert response.json["name"] == "Unprocessable Entity"
    assert response.json["errors"][0]["loc"] == ["city"]


def test_program_unknown_city(client, requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="nowhere"), status_code=404)

    response = client.get("/bff/program?city=nowhere")

    assert response.status_code == 404
    assert response.json == {
        "name": "Not Found",
        "message": "No Cineplex cinema found for 'nowhere'",
    }


def test_program_upstream_error(client, requests_mock):
    requests_mock.get(CINEMA_PAGE_URL.format(city="goslar"), status_code=503)

    response = client.get("/bff/program?city=goslar")

    assert response.status_code == 502
    assert response.json["name"] == "Bad Gateway"


def test_unknown_bff_path_is_a_json_404(client):
    response = client.get("/bff/nope")

    assert response.status_code == 404
    assert response.json["name"] == "Not Found"
