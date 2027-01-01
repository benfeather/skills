"""The forecast's page."""

from weather.advice import advice


def page(town: str, rain_mm: float, wind_kmh: float) -> str:
    return f"{town}: {advice(rain_mm, wind_kmh)}"
