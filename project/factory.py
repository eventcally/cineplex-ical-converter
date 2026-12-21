import logging
import os

from flask import Flask

from project.one_line_formatter import init_logger_with_one_line_formatter
from project.reverse_proxied import ReverseProxied


def create_app() -> Flask:
    app = Flask(
        "project",
        static_folder="presentation/web/static",
        template_folder="presentation/web/templates",
    )

    # Set by the "Flask (Vite dev server)" launch configuration: the shell then loads
    # the frontend from the Vite dev server instead of the built bundle.
    app.config["VITE_DEV_SERVER_URL"] = os.getenv("VITE_DEV_SERVER_URL")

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

    # Channels
    from project.presentation.bff import init_bff
    from project.presentation.web import init_web

    init_web(app)
    init_bff(app)

    return app
