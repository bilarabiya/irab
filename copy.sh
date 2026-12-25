#!/bin/sh
set -e
cd "$(dirname "$0")"
python3 build.py
cp data/irab.json "${1:-../bilarabiya.github.io}/public/irab/irab.json"
