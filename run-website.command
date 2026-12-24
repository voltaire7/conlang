#!/bin/sh
# Opens the website. Double-click it on a Mac, or run ./run-website.command
cd "$(dirname "$0")" && exec python3 tools/website.py serve
