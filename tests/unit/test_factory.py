import logging

import pytest

from project.factory import create_app
from project.one_line_formatter import OneLineFormatter


def test_entrypoints_expose_the_app():
    import bootstrap
    import main

    assert bootstrap.app.name == "project"
    assert main.app.name == "project"


def test_preferred_url_scheme(monkeypatch):
    monkeypatch.setenv("PREFERRED_URL_SCHEME", "https")
    app = create_app()

    assert app.config["PREFERRED_URL_SCHEME"] == "https"
    with app.test_client() as client:
        client.get("/bff/nope")
        from flask import request

        assert request.scheme == "https"


def test_vite_dev_server_url(monkeypatch):
    monkeypatch.setenv("VITE_DEV_SERVER_URL", "http://localhost:5173")

    assert create_app().config["VITE_DEV_SERVER_URL"] == "http://localhost:5173"


@pytest.fixture
def gunicorn_logger():
    logger = logging.getLogger("gunicorn.error")
    with_format = logging.StreamHandler()
    with_format.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s"))
    without_format = logging.StreamHandler()
    without_format.setFormatter(logging.Formatter())
    without_format.formatter._fmt = None
    bare = logging.StreamHandler()
    logger.handlers = [with_format, without_format, bare]
    logger.setLevel(logging.WARNING)
    yield logger
    logger.handlers = []
    logger.setLevel(logging.NOTSET)


def test_uses_gunicorn_handlers_with_one_line_format(gunicorn_logger):
    app = create_app()

    assert app.logger.handlers == gunicorn_logger.handlers
    assert app.logger.level == logging.WARNING

    with_format, without_format, bare = app.logger.handlers
    assert all(isinstance(h.formatter, OneLineFormatter) for h in app.logger.handlers)
    assert with_format.formatter._fmt == "%(asctime)s [%(levelname)s] %(message)s"

    record = logging.LogRecord("x", logging.INFO, __file__, 1, "a\nb", None, None)
    assert bare.formatter.format(record) == "a\\nb"
