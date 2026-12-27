#!/bin/bash
# bundle the film and refresh the page
cd "$(dirname "$0")/.." && npx esbuild src/hh_film.js --bundle --format=iife --outfile=hh/bundle.js --log-level=error && python3 hh/build.py
