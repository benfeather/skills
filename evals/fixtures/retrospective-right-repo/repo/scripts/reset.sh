#!/bin/sh
# Gives a clean database with the sample berths.
set -e
hb seed --reset --database booking.db
echo done
