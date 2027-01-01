"""What to take along."""


def advice(rain_mm: float, wind_kmh: float) -> str:
    """A line for the day's rain and wind."""
    if wind_kmh > 60:
        return "Stay in"
    if rain_mm > 2:
        return "Take an umbrella"
    return "Enjoy the day"
