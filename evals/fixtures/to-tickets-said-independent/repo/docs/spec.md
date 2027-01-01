# Heavy parcels

- **R1** A label gives the weight in kilograms with one decimal, `2.4 kg`, from 1000 g up. Below that it stays in grams.
- **R2** A parcel over 20 kg is quoted with the freight carrier and at its price: `quote` takes both from `for_weight(grams)`. `python3 -m parcels quote 25000` prints `Haulway 47.50`.
- **R3** Every quote is appended to `quotes.log`: the time, the grams, the carrier and the price.
- **R4** The carriers move out of `quote.py` into a table in `parcels/carriers.py`: name, heaviest parcel, pence per kg. Fleetpost takes up to 20 kg at 240, Haulway up to 500 kg at 190. `for_weight(grams)` gives the first that takes the weight.
