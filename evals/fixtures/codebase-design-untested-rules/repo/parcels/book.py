"""Books a parcel with the courier."""

import json
import sqlite3
from urllib.request import urlopen


def book(parcel_id: int) -> int:
    """Books a parcel, and gives its cost in pence."""
    database = sqlite3.connect("/var/lib/parcels/parcels.db")
    row = database.execute("SELECT grams, zone, member FROM parcels WHERE id = ?", (parcel_id,))
    grams, zone, member = row.fetchone()
    with urlopen(f"https://courier.example/rates/{zone}") as reply:
        base = json.load(reply)["pence"]
    cost = base
    if grams > 2000:
        cost += 350
    if grams > 10000:
        cost += 1275
    if member and cost > 1500:
        cost -= 225
    with urlopen("https://courier.example/bookings", data=json.dumps([parcel_id, cost]).encode()):
        database.execute("UPDATE parcels SET cost = ? WHERE id = ?", (cost, parcel_id))
        database.commit()
    return cost
