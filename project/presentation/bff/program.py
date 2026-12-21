from dataclasses import asdict

from flask import url_for

from project.presentation.bff import bff_bp
from project.presentation.bff.routing import bff_route
from project.presentation.bff.schemas import ProgramParams, ProgramResponse
from project.services.program import get_program


@bff_route(
    bff_bp,
    "/program",
    query=ProgramParams,
    response=ProgramResponse,
    summary="The programme of the Cineplex cinema in a city",
)
def program(query: ProgramParams):
    result = get_program(query.city)
    return {
        **asdict(result),
        "ical_url": url_for("web.ical", city=result.city, _external=True),
    }
