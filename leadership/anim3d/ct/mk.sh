#!/bin/bash
# bundle the film and refresh the page
cd "$(dirname "$0")/.." && npx esbuild src/ct_film.js --bundle --format=iife --outfile=ct/bundle.js --log-level=error && python3 ct/build.py
