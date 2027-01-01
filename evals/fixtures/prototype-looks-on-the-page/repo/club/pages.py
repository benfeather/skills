"""The club's pages, each made from its address."""

from urllib.parse import parse_qs, urlsplit

from club.figures import FIGURES

MEMBERS = [("Ada", 2019), ("Cy", 2021), ("Bo", 2024)]


def layout(title: str, body: str) -> str:
    return f"<!doctype html><title>{title}</title><h1>{title}</h1>{body}"


def home(query: dict[str, str]) -> str:
    return layout("Club", '<a href="/members">Members</a> <a href="/stats">This month</a>')


def members(query: dict[str, str]) -> str:
    """The members by name, or by year with `?sort=year`."""
    by = 1 if query.get("sort") == "year" else 0
    rows = "".join(
        f"<li>{name}, {year}</li>" for name, year in sorted(MEMBERS, key=lambda m: m[by])
    )
    return layout("Members", f"<ul>{rows}</ul>")


def stats(query: dict[str, str]) -> str:
    rows = "".join(f"<tr><td>{name}<td>{value:,}" for name, value in FIGURES.items())
    return layout("This month", f"<table>{rows}</table>")


ROUTES = {"/": home, "/members": members, "/stats": stats}


def render(url: str) -> str:
    """The page at an address, such as `/members?sort=year`."""
    parts = urlsplit(url)
    query = {name: values[-1] for name, values in parse_qs(parts.query).items()}
    return ROUTES[parts.path](query)
