#!/bin/bash
# bundle the film and refresh the page
cd "$(dirname "$0")/.." && npx esbuild src/si_film.js --bundle --format=iife --outfile=si/bundle.js --log-level=error && python3 si/build.py
