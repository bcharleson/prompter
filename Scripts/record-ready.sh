#!/usr/bin/env bash
# Quick readiness check across prompter + sonycam + screcord.
set -euo pipefail

echo "== prompter =="
command -v prompter
prompter doctor || true
prompter hub status || true

echo "== sonycam =="
command -v sonycam
sonycam server start
sonycam status || true

echo "== screcord =="
command -v screcord
screcord --version
screcord devices | head -40

echo
echo "Record-ready checklist:"
echo "  1) prompter push ./take.md --name 'Take' --restart"
echo "  2) Select script on Prompter in Camera Hub"
echo "  3) sonycam connect && sonycam set --iso … --shutter …"
echo "  4) sonycam liveview  (optional)"
echo "  5) sonycam rec start  …  sonycam rec stop"
echo "  6) optional: screcord record --preset tutorial --slug take"
echo "  7) sonycam pull --latest --out ~/Movies/sonycam"
