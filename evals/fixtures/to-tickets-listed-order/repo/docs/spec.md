# Due dates and the spring tidy-up

Numbered as they came up on the call with the desk.

- **R1** A loan gets a due date, `due_on`, 21 days after it is lent. Loans already in the database get theirs from `lent_on`.
- **R2** `python3 -m lend overdue` lists each loan past its due date: member, title, days late, the latest first.
- **R3** `python3 -m lend members --csv` writes every member as CSV: id, name, email, branch.
- **R4** A member's card shows the branch's name, "Northgate", where it now shows the code, "N".
- **R5** `python3 -m lend overdue --remind` sends each member on the overdue list one email that names all their late titles.
