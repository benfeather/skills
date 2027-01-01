# Export failures

Last edited by Ines, after OPS-2291.

- Symptom: the customer gets the "your export failed" mail. Nothing in the admin panel.
- Cause: the Sidekiq job loads every row at once. Above about 100,000 rows `export-worker` passes `EXPORT_MAX_RSS` and is killed. It doesn't retry, by design, since a retry would be killed too.
- It isn't the customer's data. Nothing is lost, and their orders are fine.
- What works: a shorter date range, so each file stays under 100,000 rows. A year of a big shop is about 300,000, so three or four files.
- If they can't split it: `bin/requeue --big <export id>` runs it on the large host overnight. They need to write to support@market.example with the shop's name and the dates, and get the file by mail the next morning.
- Real fix is streaming the rows, in OPS-2304. No date.
