from flask import Flask


def init_web(app: Flask):
    """Initialize the web channel: the iCalendar feed and the shell of the Vue frontend."""
    from project.presentation.web.views import web_bp
    from project.presentation.web.vite import vite_entry

    app.jinja_env.globals["vite_entry"] = vite_entry
    app.register_blueprint(web_bp)
