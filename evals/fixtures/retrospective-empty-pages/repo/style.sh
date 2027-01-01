#!/bin/sh
# Checks the scripts' style.
cd "$(dirname "$0")"
exec shellcheck ./*.sh
