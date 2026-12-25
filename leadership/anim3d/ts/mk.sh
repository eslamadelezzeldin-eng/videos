#!/bin/bash
# bundle the film and refresh the page
cd "$(dirname "$0")/.." && npx esbuild src/ts_film.js --bundle --format=iife --outfile=ts/bundle.js --log-level=error && python3 ts/build.py
