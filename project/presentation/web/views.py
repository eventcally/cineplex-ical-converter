from flask import Blueprint, Response, abort, request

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


@web_bp.route("/")
def index():
    """The feed: `/` and `/?city=<slug>` are the URLs calendar clients subscribe to."""
    return _ical_response()


@web_bp.route("/ical")
def ical():
    """The iCalendar feed: `/ical?city=<slug>`."""
    return _ical_response()
