#!/bin/sh
# Runs the whole demo. Needs Python 3.11+ and nothing else.
cd "$(dirname "$0")" && PYTHONPATH=src exec python3 -m korea_kit demo
