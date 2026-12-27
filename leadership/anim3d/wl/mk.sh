#!/bin/bash
# bundle the film and refresh the page
cd "$(dirname "$0")/.." && npx esbuild src/wl_film.js --bundle --format=iife --outfile=wl/bundle.js --log-level=error && python3 wl/build.py
