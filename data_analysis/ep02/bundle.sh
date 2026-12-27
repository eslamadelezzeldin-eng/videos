cd "$(dirname "$0")"; NODE_PATH=../../forecasting_nilahome/node_modules ../../forecasting_nilahome/node_modules/.bin/esbuild shots3d/shots.js --bundle --minify --outfile=build/b.js --log-level=error
