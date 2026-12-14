#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
npm run typecheck
npm run build
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
name=moodwave-community
mkdir -p "$stage/$name/dist"
cp plugin.json package.json main.py LICENSE "$stage/$name/"
cp dist/index.js "$stage/$name/dist/"
cp node_modules/@decky/api/LICENSE "$stage/$name/DECKY-API-LICENSE"
cp -R node_modules/@decky/api/src "$stage/$name/decky-api-source"
(cd "$stage" && zip -qr "$name.zip" "$name")
mv "$stage/$name.zip" .
