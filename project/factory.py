import logging
import os

from flask import Flask

from project.one_line_formatter import init_logger_with_one_line_formatter
from project.reverse_proxied import ReverseProxied


def create_app() -> Flask:
    app = Flask("project", static_folder=None)

    # Proxy handling
    preferred_url_scheme = os.getenv("PREFERRED_URL_SCHEME")
    if preferred_url_scheme:
        app.config["PREFERRED_URL_SCHEME"] = preferred_url_scheme

    app.wsgi_app = ReverseProxied(app.wsgi_app, app)

    # Gunicorn logging
    gunicorn_logger = logging.getLogger("gunicorn.error")
    if gunicorn_logger.handlers:
        app.logger.handlers = gunicorn_logger.handlers
        app.logger.setLevel(gunicorn_logger.level)

    # One line logging
    init_logger_with_one_line_formatter(logging.getLogger())
    init_logger_with_one_line_formatter(app.logger)

    from project.presentation.web import init_web

    init_web(app)

    return app
