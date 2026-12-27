#!/bin/bash
# bundle the channel pictures and refresh the page
cd "$(dirname "$0")/.." && npx esbuild src/ch_film.js --bundle --format=iife --outfile=ch/bundle.js --log-level=error && python3 ch/build.py
