from flask import Flask


def init_web(app: Flask):
    """Initialize the web channel: the iCalendar feed."""
    from project.presentation.web.views import web_bp

    app.register_blueprint(web_bp)
