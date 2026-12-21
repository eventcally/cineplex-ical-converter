from project.services.program import DEFAULT_CITY


def build_boot_data() -> dict:
    """The JSON the shell hands to the Vue app (`#boot`)."""
    return {
        "bffBase": "/bff",
        "defaultCity": DEFAULT_CITY,
    }
