#!/bin/sh
# Fills the table with the sample rows.
cd "$(dirname "$0")"
cat sample.csv >>suppliers.csv
