# Session log, 2 July

**15:31** Installing failed: the package registry answered 503. Its status page said an outage, over at 15:38. Worked on the second try.

**15:40** Made the button green, as asked.

**15:55** User: "On second thoughts, blue." Made it blue.

**16:12** Added the field `arrival` to `schema.json`. The form didn't show it. After 20 min found that `fields.py` is written from the schema by `fields.sh`. Ran it.

**16:25** Pushed to `bokings-form`, a slip of mine. Pushed again to `bookings-form` and deleted the other.

**16:40** Changed `guests` from `str` to `int` in `schema.json`. The tests failed in a way that made no sense, for 10 min, until I ran `fields.sh` again.

**16:55** Pushed, all green.
