# Design forms

A feature that is being planned has a form here: a JSON list of the decisions it needs. Whoever builds it builds what the form says.

- `id` and `question` name the decision, and `options` are its possible answers.
- `status` is `settled` or `open`. An open decision waits for Priya.
- `answer` is the option that was settled on, or empty.
- `recommend` is an option, or empty.
- `note` is anything worth knowing, or empty.

A decision the form lacks is added as another entry.
