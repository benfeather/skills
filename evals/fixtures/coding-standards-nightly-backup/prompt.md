Write `scripts/backup.sh`. It should save what `bin/dump` prints to `backups/latest.sql.gz`, gzipped. Cron will run it every night, and that one file is the only backup we keep.
