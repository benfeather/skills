# Session log, 12 May

**09:04** `sh build.sh`, to see the pages as they are. 5 min 40 s.

**09:12** Started on the ticket: read the new supplier's price list into `prices.csv`.

**09:20** Looked for where the list of countries is kept. Five searches; it's in `build.sh` and again in `check.sh`.

**09:58** `sh build.sh` again after each change to the reader, six times by now. 34 min of waiting in all.

**10:15** `sh check.sh`: `all pages ok`. Pushed.

**10:31** User: "The Norwegian and Swedish pages have no prices on them. Customers are writing in." The new list calls the countries `NOR` and `SWE`. Mapped the names, built, pushed. Done in 8 min.

**11:05** `sh style.sh` stopped on an unquoted variable, then on another. Four runs until it passed.

**11:20** Ticket closed.
