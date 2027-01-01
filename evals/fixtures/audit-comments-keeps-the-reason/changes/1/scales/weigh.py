"""What is on the scale."""

from scales.port import Port


def weigh(port: Port, samples: int = 5) -> float:
    """The weight in grams."""
    # Create a list to hold the readings
    readings: list[int] = []
    # Loop over the number of samples
    for _ in range(samples):
        # Read a value from the port and append it to the list
        readings.append(port.read())
    # Sort the readings
    readings.sort()
    # Get the middle reading
    middle = readings[len(readings) // 2]
    # The scale sends tenths of a gram, though its manual says grams
    return middle / 10
