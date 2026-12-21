from flask import Blueprint, Response, abort, render_template, request

from project.presentation.web.boot import build_boot_data
from project.presentation.web.ical import build_calendar
from project.services.program import (
    DEFAULT_CITY,
    CinemaNotFoundError,
    InvalidCityError,
    UpstreamError,
    get_program,
)

web_bp = Blueprint("web", __name__)


def _ical_response() -> Response:
    try:
        program = get_program(request.args.get("city", DEFAULT_CITY))
    except InvalidCityError as e:
        abort(400, description=str(e))
    except CinemaNotFoundError as e:
        abort(404, description=str(e))
    except UpstreamError as e:
        abort(502, description=str(e))

    return Response(
        build_calendar(program),
        mimetype="text/calendar",
        headers={"Content-disposition": "attachment; filename=cineplex.ics"},
    )


def _asks_for_html() -> bool:
    # Only an explicit text/html counts (browsers send it); `*/*` alone, as sent by
    # calendar clients and curl, does not.
    return any(mimetype == "text/html" for mimetype, _ in request.accept_mimetypes)


@web_bp.route("/")
def index():
    """The Vue frontend for browsers; the feed for everything else.

    `/` and `/?city=<slug>` were the feed URLs before the frontend existed and are
    subscribed to by calendar clients, so they keep answering text/calendar.
    """
    if "city" in request.args or not _asks_for_html():
        response = _ical_response()
    else:
        response = Response(
            render_template("shell.html", entry="public", boot=build_boot_data())
        )
    response.vary.add("Accept")
    return response


@web_bp.route("/ical")
def ical():
    """The iCalendar feed: `/ical?city=<slug>`."""
    return _ical_response()
