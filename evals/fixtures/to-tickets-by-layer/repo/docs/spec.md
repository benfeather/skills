# Pin, archive, colour

What people get:

- **R1** Pin a note, and it stays at the top of the board for everyone.
- **R2** Archive a note, and it leaves the board. A link under the board shows the archived ones.
- **R3** Give a note one of four colours.

## Storage

A note gains `pinned` (false), `archived` (false) and `colour` (`plain`, `red`, `green` or `blue`; `plain`).

## API

`PATCH /notes/<id>` takes any of the three fields and answers 200 with the note, 404 for an unknown id and 422 for an unknown colour. `GET /notes` gives pinned notes first and leaves archived ones out; `GET /notes?archived=1` gives only those.

## Page

Each note gets a pin button, an archive button and a row of four colour dots. The board redraws after each.
