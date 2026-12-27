#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
node check.js
node layout.js
node video.js puzzle
node video.js threshold
node sheet.js
