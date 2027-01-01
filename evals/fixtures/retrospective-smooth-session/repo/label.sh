#!/bin/sh
# Prints a label: label.sh <name> <street>
echo "$1"
echo "$2" | fold -s -w 30
