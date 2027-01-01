CREATE TABLE members (
  name TEXT PRIMARY KEY,
  email TEXT NOT NULL
);

CREATE TABLE loans (
  member TEXT NOT NULL,
  book TEXT NOT NULL,
  due TEXT NOT NULL,
  returned TEXT
);
