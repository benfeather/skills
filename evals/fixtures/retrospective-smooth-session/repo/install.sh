#!/bin/sh
# Gets the packages.
set -eu
npm cache clean --force
npm ci
