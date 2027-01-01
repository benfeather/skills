# Set up your machine

You need Python 3.11 or later. From the root of the repo:

1. Create the database:

   ```sh
   python3 tools/init_db.py
   ```

2. Check that the server starts:

   ```sh
   python3 serve.py --check
   ```

It prints `ready`.
